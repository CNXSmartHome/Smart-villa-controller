/**
 * @file mqtt_command.c
 * @brief Pure MQTT command parser + remote-control gate + ACK (see header).
 *
 * A minimal, bounded, flat-object JSON scanner (no recursion, no allocation) is
 * used deliberately: command payloads are small and flat, and the security review
 * requires "no dynamic unbounded string operations".
 */
#include "mqtt_command.h"
#include "mqtt_payloads.h"   /* MQTT_PAYLOAD_SCHEMA */
#include "svc_json.h"
#include <string.h>
#include <stdio.h>
#include <stdarg.h>
#include <inttypes.h>
#include <limits.h>

/* ---- bounded flat-JSON scanner ------------------------------------------- */

static bool is_ws(char c) { return c == ' ' || c == '\t' || c == '\n' || c == '\r'; }

/* The char after a scalar value must be a JSON delimiter (',' or '}') so trailing
   garbage like `"relay":2x` is rejected ("payload parses fully as bounded JSON"). */
static bool delim_ok(const char *p, const char *end)
{
    while (p < end && is_ws(*p)) p++;
    return (p >= end) || *p == ',' || *p == '}';
}

/*
 * Enforce the spec's FLAT-object shape: between the outer braces there must be
 * no '{', '[', '}' or ']' outside of string literals. This guarantees
 * find_value() can only ever match a TOP-LEVEL key — a payload like
 * `{"type":"ping","meta":{"type":"relay_set","on":true}}` is rejected outright
 * instead of risking the nested keys being read as command fields. It also
 * rejects concatenated objects (`{..}{..}`) that the first/last-brace bounds
 * check alone would let through. Escapes inside strings are honored.
 */
static bool payload_is_flat(const char *j, size_t a, size_t z)
{
    bool in_str = false;
    for (size_t i = a + 1; i + 1 < z; ++i) {   /* scan strictly inside {...} */
        char c = j[i];
        if (in_str) {
            if (c == '\\') { i++; continue; }  /* skip escaped char */
            if (c == '"')  { in_str = false; }
            continue;
        }
        if (c == '"') { in_str = true; continue; }
        if (c == '{' || c == '[' || c == '}' || c == ']') {
            return false;                      /* nested/stray container */
        }
    }
    return !in_str;                            /* string running into '}' */
}

/* Return a pointer to the value just after `"key"` <ws> ':' <ws>, or NULL. The
   key's opening quote must sit at an object boundary (preceded by '{' or ',',
   skipping ws) so a key pattern embedded inside a string value is never matched. */
static const char *find_value(const char *j, size_t len, const char *key)
{
    size_t klen = strlen(key);
    for (size_t i = 0; i + klen + 2 <= len; ++i) {
        if (j[i] != '"' || strncmp(&j[i + 1], key, klen) != 0 ||
            j[i + 1 + klen] != '"') {
            continue;
        }
        /* boundary: previous non-ws char must be '{' or ',' */
        size_t b = i;
        while (b > 0 && is_ws(j[b - 1])) b--;
        if (b == 0 || (j[b - 1] != '{' && j[b - 1] != ',')) {
            continue;
        }
        size_t p = i + 1 + klen + 1;               /* just past closing quote */
        while (p < len && is_ws(j[p])) p++;
        if (p >= len || j[p] != ':') continue;     /* not a key:value pair    */
        p++;
        while (p < len && is_ws(j[p])) p++;
        return (p < len) ? &j[p] : NULL;
    }
    return NULL;
}

/* Copy a JSON string value at @p v (which must point at the opening quote) into
   @p out, handling \" and \\; bounded by @p cap. Returns true on success. */
static bool read_str(const char *v, const char *end, char *out, size_t cap)
{
    if (v >= end || *v != '"' || cap == 0) return false;
    v++;
    size_t o = 0;
    while (v < end && *v != '"') {
        char c = *v++;
        if (c == '\\' && v < end) {                /* minimal unescape        */
            char e = *v++;
            c = (e == 'n') ? '\n' : (e == 't') ? '\t' : e;
        }
        if (o + 1 >= cap) return false;            /* would overflow -> reject */
        out[o++] = c;
    }
    if (v >= end || *v != '"') return false;       /* unterminated string     */
    out[o] = '\0';
    return delim_ok(v + 1, end);                    /* value must be delimited */
}

static bool read_long(const char *v, const char *end, long *out)
{
    if (v >= end) return false;
    bool neg = false;
    if (*v == '-') { neg = true; v++; }
    if (v >= end || *v < '0' || *v > '9') return false;
    long n = 0;
    while (v < end && *v >= '0' && *v <= '9') {
        int d = *v++ - '0';
        if (n > (LONG_MAX - d) / 10) return false;  /* overflow guard -> reject */
        n = n * 10 + d;
    }
    if (!delim_ok(v, end)) return false;            /* trailing garbage        */
    *out = neg ? -n : n;
    return true;
}

static bool read_u64(const char *v, const char *end, uint64_t *out)
{
    if (v >= end || *v < '0' || *v > '9') return false;
    uint64_t n = 0;
    while (v < end && *v >= '0' && *v <= '9') {
        uint64_t d = (uint64_t)(*v++ - '0');
        if (n > (UINT64_MAX - d) / 10u) return false;   /* overflow guard      */
        n = n * 10u + d;
    }
    if (!delim_ok(v, end)) return false;
    *out = n;
    return true;
}

static bool read_bool(const char *v, const char *end, bool *out)
{
    if ((size_t)(end - v) >= 4 && strncmp(v, "true", 4) == 0 && delim_ok(v + 4, end)) {
        *out = true;  return true;
    }
    if ((size_t)(end - v) >= 5 && strncmp(v, "false", 5) == 0 && delim_ok(v + 5, end)) {
        *out = false; return true;
    }
    return false;
}

static mqtt_cmd_type_t map_type(const char *s)
{
    if (strcmp(s, "relay_set") == 0)     return MQTT_CMD_TYPE_RELAY_SET;
    if (strcmp(s, "scene") == 0)         return MQTT_CMD_TYPE_SCENE;
    if (strcmp(s, "config_reload") == 0) return MQTT_CMD_TYPE_CONFIG_RELOAD;
    if (strcmp(s, "ping") == 0)          return MQTT_CMD_TYPE_PING;
    return MQTT_CMD_TYPE_UNKNOWN;
}

svc_err_t mqtt_cmd_parse(const char *json, size_t len, mqtt_cmd_t *out)
{
    if (json == NULL || out == NULL || len == 0 || len > 1024) {
        return SVC_ERR_OUT_OF_RANGE;               /* empty/oversized -> reject */
    }
    /* Must be a single JSON object: first non-ws '{' and last non-ws '}'. */
    size_t a = 0, z = len;
    while (a < len && is_ws(json[a])) a++;
    while (z > a && is_ws(json[z - 1])) z--;
    if (a >= z || json[a] != '{' || json[z - 1] != '}') {
        return SVC_ERR_OUT_OF_RANGE;
    }
    /* Spec: commands are a single FLAT object — reject nested objects/arrays so
       keys inside a sub-object can never be misread as top-level fields. */
    if (!payload_is_flat(json, a, z)) {
        return SVC_ERR_OUT_OF_RANGE;
    }
    memset(out, 0, sizeof(*out));
    out->relay = -1;
    const char *end = json + len;

    /* id + source are required (id is echoed in the ACK). */
    const char *v = find_value(json, len, "id");
    if (!v || !read_str(v, end, out->id, sizeof(out->id)) || out->id[0] == '\0') {
        return SVC_ERR_OUT_OF_RANGE;
    }
    v = find_value(json, len, "source");
    if (!v || !read_str(v, end, out->source, sizeof(out->source))) {
        return SVC_ERR_OUT_OF_RANGE;
    }

    char type_s[24] = {0};
    v = find_value(json, len, "type");
    if (!v || !read_str(v, end, type_s, sizeof(type_s))) {
        return SVC_ERR_OUT_OF_RANGE;
    }
    out->type = map_type(type_s);                  /* UNKNOWN is valid; gate rejects */

    long relay = -1;
    v = find_value(json, len, "relay");
    if (v && read_long(v, end, &relay)) {
        out->relay = (relay > 2147483647L || relay < -2147483647L) ? -1 : (int)relay;
    }
    bool on = false;
    v = find_value(json, len, "on");
    if (v && read_bool(v, end, &on)) out->on = on;

    uint64_t ts = 0;
    v = find_value(json, len, "ts_ms");
    if (v && read_u64(v, end, &ts)) { out->ts_ms = ts; out->has_ts = true; }

    return SVC_OK;
}

/* ---- remote-control gate -------------------------------------------------- */

mqtt_gate_result_t mqtt_cmd_gate(const mqtt_cmd_t *cmd, const mqtt_gate_ctx_t *ctx)
{
    if (cmd == NULL || ctx == NULL) {
        return MQTT_GATE_REJ_UNKNOWN_TYPE;
    }
    switch (cmd->type) {
    case MQTT_CMD_TYPE_PING:
    case MQTT_CMD_TYPE_CONFIG_RELOAD:
        return ctx->connected ? MQTT_GATE_OK : MQTT_GATE_REJ_DISCONNECTED;
    case MQTT_CMD_TYPE_SCENE:
        return MQTT_GATE_UNSUPPORTED;              /* not implemented in Phase 2 */
    case MQTT_CMD_TYPE_RELAY_SET:
        break;
    case MQTT_CMD_TYPE_UNKNOWN:
    default:
        return MQTT_GATE_REJ_UNKNOWN_TYPE;
    }

    /* relay_set: every output gate must pass (spec §7 order). */
    if (!ctx->provisioned)          return MQTT_GATE_REJ_UNPROVISIONED;
    if (!ctx->connected)            return MQTT_GATE_REJ_DISCONNECTED;
    if (!ctx->allow_remote_control) return MQTT_GATE_REJ_REMOTE_DISABLED;
    if (cmd->relay < 0 || cmd->relay >= (int)ctx->relay_count) return MQTT_GATE_REJ_RANGE;
    if (ctx->fault_latched)         return MQTT_GATE_REJ_FAULT;
    /* Gate #10: local failsafe wins. Never energize against an active safe-off. */
    if (!ctx->control_allows_output) return MQTT_GATE_REJ_FAILSAFE;
    /* Staleness: reject a command whose timestamp is outside the window in EITHER
       direction (a far-future ts must not pass until wall-clock catches up). */
    if (cmd->has_ts && ctx->command_timeout_ms > 0) {
        uint64_t diff = (ctx->now_ms >= cmd->ts_ms) ? (ctx->now_ms - cmd->ts_ms)
                                                    : (cmd->ts_ms - ctx->now_ms);
        if (diff > (uint64_t)ctx->command_timeout_ms) return MQTT_GATE_REJ_STALE;
    }
    return MQTT_GATE_OK;
}

const char *mqtt_gate_result_str(mqtt_gate_result_t r)
{
    switch (r) {
    case MQTT_GATE_OK:                  return "";
    case MQTT_GATE_REJ_UNPROVISIONED:   return "device not provisioned";
    case MQTT_GATE_REJ_DISCONNECTED:    return "not connected";
    case MQTT_GATE_REJ_REMOTE_DISABLED: return "remote control disabled";
    case MQTT_GATE_REJ_UNKNOWN_TYPE:    return "unknown command";
    case MQTT_GATE_REJ_RANGE:           return "relay out of range";
    case MQTT_GATE_REJ_FAULT:           return "fault latched; safe-off";
    case MQTT_GATE_REJ_FAILSAFE:        return "local failsafe safe-off active";
    case MQTT_GATE_REJ_STALE:           return "stale command";
    case MQTT_GATE_UNSUPPORTED:         return "unsupported";
    default:                            return "rejected";
    }
}

/* ---- ACK builder ---------------------------------------------------------- */

static bool ack_ap(char *buf, size_t cap, size_t *pos, const char *fmt, ...)
{
    if (*pos >= cap) return false;
    va_list a; va_start(a, fmt);
    int w = vsnprintf(buf + *pos, cap - *pos, fmt, a);
    va_end(a);
    if (w < 0 || (size_t)w >= cap - *pos) { *pos = cap; return false; }
    *pos += (size_t)w;
    return true;
}

int mqtt_cmd_build_ack(char *buf, size_t cap, const char *id, bool ok,
                       const char *error, uint32_t relay_state)
{
    char id_esc[MQTT_CMD_ID_MAX * 6 + 1];
    char er_esc[96];
    if (svc_json_escape_n(id ? id : "", id ? strnlen(id, MQTT_CMD_ID_MAX) : 0,
                          id_esc, sizeof(id_esc)) != SVC_OK) id_esc[0] = '\0';
    if (svc_json_escape_n(error ? error : "", error ? strnlen(error, 80) : 0,
                          er_esc, sizeof(er_esc)) != SVC_OK) er_esc[0] = '\0';
    size_t p = 0;
    bool good = ack_ap(buf, cap, &p,
        "{\"schema\":%d,\"id\":\"%s\",\"ok\":%s,\"error\":\"%s\",\"relay_state\":%" PRIu32 "}",
        MQTT_PAYLOAD_SCHEMA, id_esc, ok ? "true" : "false", er_esc, relay_state);
    return good ? (int)p : -1;
}
