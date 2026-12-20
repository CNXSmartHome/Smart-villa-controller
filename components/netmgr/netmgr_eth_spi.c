/**
 * @file netmgr_eth_spi.c
 * @brief SPI clock policy for the optional SPI Ethernet controller (see header).
 */
#include "netmgr_eth_spi.h"

_Static_assert(NETMGR_ETH_SPI_DEFAULT_HZ <= NETMGR_ETH_SPI_MAX_HZ,
               "SVC_ETH_SPI_CLOCK_HZ exceeds the 20 MHz EVT ceiling");
_Static_assert(NETMGR_ETH_SPI_DEFAULT_HZ >= NETMGR_ETH_SPI_MIN_HZ,
               "SVC_ETH_SPI_CLOCK_HZ below the 1 MHz minimum");

static uint32_t clamp_hz(uint32_t hz)
{
    if (hz > NETMGR_ETH_SPI_MAX_HZ) {
        return NETMGR_ETH_SPI_MAX_HZ;
    }
    if (hz < NETMGR_ETH_SPI_MIN_HZ) {
        return NETMGR_ETH_SPI_MIN_HZ;
    }
    return hz;
}

uint32_t netmgr_eth_spi_clock_hz(uint32_t requested_hz)
{
    if (requested_hz == 0u) {
        return clamp_hz(NETMGR_ETH_SPI_DEFAULT_HZ);
    }
    return clamp_hz(requested_hz);
}
