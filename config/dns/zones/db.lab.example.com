$TTL 3600
@   IN  SOA dns.lab.example.com. admin.lab.example.com. (
        2024010101 ; serial
        3600       ; refresh
        900        ; retry
        604800     ; expire
        86400 )    ; minimum

    IN  NS  dns.lab.example.com.

dns IN  A   192.168.100.10
pxe IN  A   192.168.100.20
web IN  A   192.168.100.30
