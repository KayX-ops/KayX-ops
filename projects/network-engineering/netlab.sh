# Shared helpers for fresh, isolated Linux network namespaces.
[[ $EUID == 0 ]] || { echo 'Use a disposable Linux VM'; exit 1; }
tmp=$(mktemp -d)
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
nodes(){
 for n in "$@"; do
  ip netns add "mk-$$-$n"
  made+=("mk-$$-$n")
  ns "$n" ip link set lo up
 done
}
cable(){
 ns "$1" ip link add "$2" type veth peer name "$4" netns "mk-$$-$3"
}
port(){
 ns "$1" ip address add "$3" dev "$2"
 ns "$1" ip link set "$2" up
}
