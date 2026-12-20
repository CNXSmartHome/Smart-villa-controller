/**
 * @file netmgr_eth_spi.h
 * @brief SPI clock policy for the optional SPI Ethernet controller (W5500 on J9).
 *
 * EVT-R7 hardware facts (docs/svc100_din_evt_r7/engineering/r7_claude/RD-153):
 *  - ETH_SCLK / ETH_MOSI / ETH_MISO are on ESP32 GPIO32 / GPIO33 / GPIO35, i.e. NOT the
 *    SPI2/SPI3 IO_MUX pins, so the SPI master runs through the GPIO matrix.
 *  - Worst-case read timing (GPIO matrix + 74LVC125A + W5500 tOV + board) gives a
 *    full-duplex ceiling of about 20 MHz.
 *
 * Policy (engineering owner, EVT-R7 closure item 4):
 *  - default 10 MHz during EVT (Kconfig SVC_ETH_SPI_CLOCK_HZ);
 *  - hard ceiling 20 MHz, enforced at build time (Kconfig range + static assert) and
 *    at run time (netmgr_eth_spi_clock_hz()), pending timing/reliability validation.
 *
 * Pure logic: no ESP-IDF dependency, unit-tested on the host (tests/host).
 */
#ifndef NETMGR_ETH_SPI_H
#define NETMGR_ETH_SPI_H

#include <stdint.h>

#ifdef __cplusplus
extern "C" {
#endif

/** Hard ceiling, Hz. Do not raise without timing + reliability evidence and review. */
#define NETMGR_ETH_SPI_MAX_HZ      20000000u
/** Lowest clock accepted, Hz (below this a request is treated as a configuration error). */
#define NETMGR_ETH_SPI_MIN_HZ       1000000u

#ifdef CONFIG_SVC_ETH_SPI_CLOCK_HZ
#define NETMGR_ETH_SPI_DEFAULT_HZ  ((uint32_t)CONFIG_SVC_ETH_SPI_CLOCK_HZ)
#else
#define NETMGR_ETH_SPI_DEFAULT_HZ  10000000u   /* EVT default when built without Kconfig (host tests) */
#endif

/**
 * @brief Effective SPI clock for the Ethernet controller.
 * @param requested_hz Requested clock in Hz; 0 selects the configured default.
 * @return requested_hz clamped to [NETMGR_ETH_SPI_MIN_HZ, NETMGR_ETH_SPI_MAX_HZ];
 *         the default (itself clamped) when requested_hz is 0.
 */
uint32_t netmgr_eth_spi_clock_hz(uint32_t requested_hz);

#ifdef __cplusplus
}
#endif

#endif /* NETMGR_ETH_SPI_H */
