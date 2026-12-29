# Set the same temporary metroSecret variable in this CHR console before import.
:global metroSecret
:if ([:len $metroSecret] < 16) do={ :error "Set metroSecret before importing" }
/interface pppoe-client add name=metro-client interface=ether2 service-name=metro user=pta01 password=$metroSecret add-default-route=no disabled=no
:set metroSecret
:delay 10s
/interface pppoe-client monitor metro-client once
/ping 10.88.0.1 count=4
