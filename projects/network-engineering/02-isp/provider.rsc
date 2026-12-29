# Isolated RouterOS v7 CHR only. Run once on a clean snapshot.
# Set :global metroSecret "your unique temporary password" in this console first.
:global metroSecret
:if ([:len $metroSecret] < 16) do={ :error "Set metroSecret before importing" }
/ip pool add name=leases ranges=10.88.0.10-10.88.0.19
/ppp profile add name=access-lab local-address=10.88.0.1 remote-address=leases
/ppp secret add name=pta01 password=$metroSecret service=pppoe profile=access-lab
/interface pppoe-server server add interface=ether2 service-name=metro default-profile=access-lab disabled=no
:set metroSecret
