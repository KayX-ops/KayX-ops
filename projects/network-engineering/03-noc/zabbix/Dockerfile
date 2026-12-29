FROM debian:bookworm-slim
RUN apt-get update && apt-get install -y --no-install-recommends snmpd && rm -rf /var/lib/apt/lists/*
COPY snmp.sh /snmp.sh
ENTRYPOINT ["sh","/snmp.sh"]
