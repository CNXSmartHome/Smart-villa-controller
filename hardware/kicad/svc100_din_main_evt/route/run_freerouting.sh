#!/bin/bash
# Freerouting 2.x headless run on the Cowork Linux VM (Java 21 unpacked from Ubuntu's openjdk-21-jre-headless package into ~/jdk21)
unset JAVA_TOOL_OPTIONS
J=$HOME/jdk21/root/usr/lib/jvm/java-21-openjdk-arm64/bin/java
cd "$(dirname "$0")"
exec $J -Xmx2200m -jar $HOME/jdk21/freerouting.jar -de svc100_din_main_evt_fr.dsn -do svc100_din_main_evt_fr.ses -mp 100 -mt 3 \
  --gui.enabled=false --api_server.enabled=false --usage_and_diagnostic_data.disable_analytics=true -dct 0
