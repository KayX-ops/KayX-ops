#!/usr/bin/env bash
# Disposable Linux VM only. No external interfaces, physical routes or existing keys.
set -euo pipefail
cd "$(dirname "$0")"
[[ $EUID == 0 ]] || exit 1
umask 077
tmp=$(mktemp -d /run/mzansi.XXXXXXXX)
made=()
close_lab(){
 for ns in "${made[@]}"; do
   ip netns pids "$ns" | xargs -r kill 2>/dev/null || true
   ip netns del "$ns"
 done
 rm -rf "$tmp"
}
trap close_lab EXIT
ns(){ ip netns exec "mk-$$-$1" "${@:2}"; }
for n in pta jhb staff guest web; do
 ip netns add "mk-$$-$n"
 made+=("mk-$$-$n")
 ns "$n" ip link set lo up
done
link(){
 ns "$1" ip link add "$2" type veth peer name "$5" netns "mk-$$-$4"
 ns "$1" ip address add "$3" dev "$2"
 ns "$4" ip address add "$6" dev "$5"
 ns "$1" ip link set "$2" up
 ns "$4" ip link set "$5" up
}
link pta wan0 192.0.2.1/30 jhb wan1 192.0.2.2/30
ns jhb ip link set wan1 down
ns jhb ip link set wan1 name wan0
ns jhb ip link set wan0 up
link pta staff0 10.40.10.1/24 staff eth0 10.40.10.5/24
link pta guest0 10.40.50.1/24 guest eth0 10.40.50.8/24
link jhb lan0 10.41.60.1/24 web eth0 10.41.60.10/24
ns staff ip route add default via 10.40.10.1
ns guest ip route add default via 10.40.50.1
ns web ip route add default via 10.41.60.1
ns jhb ip route add 10.40.50.0/24 via 192.0.2.1
for r in pta jhb; do
 ns "$r" sysctl -q -w net.ipv4.ip_forward=1
 wg genkey >"$tmp/$r"
 wg pubkey <"$tmp/$r" >"$tmp/$r.pub"
 ns "$r" ip link add wg0 type wireguard
 ns "$r" wg set wg0 private-key "$tmp/$r" listen-port 51820
done
ns pta wg set wg0 peer "$(cat "$tmp/jhb.pub")" allowed-ips 10.200.0.2/32,10.41.60.0/24 endpoint 192.0.2.2:51820
ns jhb wg set wg0 peer "$(cat "$tmp/pta.pub")" allowed-ips 10.200.0.1/32,10.40.10.0/24 endpoint 192.0.2.1:51820
ns pta ip addr add 10.200.0.1/30 dev wg0
ns jhb ip addr add 10.200.0.2/30 dev wg0
for r in pta jhb; do ns "$r" ip link set wg0 up; done
ns pta ip route add 10.41.60.0/24 dev wg0
ns jhb ip route add 10.40.10.0/24 dev wg0
apply(){
 ns "$1" nft -c -f "$2"
 ns "$1" nft -f "$2"
 ns "$1" nft list ruleset >"$tmp/$1.backup"
 ns web nft -c -f "$tmp/$1.backup" || return 1
}
apply pta policy.nft
apply jhb johannesburg.nft
ns pta ping -c 2 -W 2 10.200.0.2
ns pta wg show wg0 latest-handshakes | awk '$2>0{ok=1} END{exit !ok}'
echo 'PASS WireGuard handshake and tunnel ping'
# Temporary test certificate. Trust only this certificate in the lab client.
openssl req -x509 -newkey rsa:2048 -nodes -days 1 -subj /CN=lab.test -addext 'subjectAltName=IP:192.0.2.2,IP:10.41.60.10' -keyout "$tmp/key" -out "$tmp/cert" 2>/dev/null
for n in jhb web; do
 ip netns exec "mk-$$-$n" openssl s_server -quiet -www -accept 443 -key "$tmp/key" -cert "$tmp/cert" >"$tmp/$n.log" 2>&1 &
done
# A single-use key is restricted to exporting the current firewall policy.
mkdir -p /run/sshd
ssh-keygen -q -N '' -t ed25519 -f "$tmp/host"
ssh-keygen -q -N '' -t ed25519 -f "$tmp/operator"
printf 'restrict,command="/usr/sbin/nft list ruleset" %s\n' "$(cat "$tmp/operator.pub")" >"$tmp/auth"
printf '10.40.10.1 %s\n' "$(cat "$tmp/host.pub")" >"$tmp/known"
cat >"$tmp/config" <<CONF
ListenAddress 10.40.10.1
HostKey $tmp/host
PidFile $tmp/pid
AuthorizedKeysFile $tmp/auth
PermitRootLogin forced-commands-only
PasswordAuthentication no
KbdInteractiveAuthentication no
UsePAM yes
DisableForwarding yes
AllowUsers root
CONF
ip netns exec "mk-$$-pta" /usr/sbin/sshd -D -e -f "$tmp/config" >"$tmp/ssh.log" 2>&1 &
sleep 1
https(){ ns "$1" curl --noproxy '*' -fsS --max-time 3 --cacert "$tmp/cert" "https://$2/" >/dev/null; }
https staff 10.41.60.10
https guest 192.0.2.2
echo 'PASS staff internal HTTPS and guest public HTTPS'
backup(){ ns "$1" ssh -F /dev/null -o UserKnownHostsFile="$tmp/known" -o StrictHostKeyChecking=yes -o IdentitiesOnly=yes -o BatchMode=yes -o ConnectTimeout=3 -i "$tmp/operator" root@10.40.10.1 export; }
backup staff >"$tmp/remote.nft" || { tail "$tmp/ssh.log"; exit 1; }
grep -q 'table inet branch_lab' "$tmp/remote.nft"
echo 'PASS restricted SSH firewall backup'
if https guest 10.41.60.10; then exit 1; else [[ $? == 28 ]]; fi
if backup guest > /dev/null 2>"$tmp/denied"; then exit 1; fi
grep -qi 'timed out' "$tmp/denied"
echo 'PASS guest internal HTTPS and SSH blocked'
ns pta nft list ruleset
ns pta nft delete table inet branch_lab
ns pta nft -f "$tmp/remote.nft"
https staff 10.41.60.10
echo 'PASS restored firewall and retested staff access'
