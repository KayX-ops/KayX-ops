set -eu
umask 077
printf 'agentaddress udp:161\nrocommunity %s default\nsysLocation Pretoria-Lab\n' "$READ_STRING" >/tmp/agent.conf
exec /usr/sbin/snmpd -f -Lo -C -c /tmp/agent.conf
