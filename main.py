from flask import Flask, render_template, request
import ipaddress

app = Flask(__name__)

@app.route("/", methods=["GET", "POST"])
def index():
    masks = []
    for i in range(0, 33):
        if i == 0:
            masks.append({"prefix": i, "display": "/0"})
        else:
            netmask = str(ipaddress.IPv4Network(f"0.0.0.0/{i}").netmask)
            masks.append({"prefix": i, "display": f"/{i} ({netmask})"})

    result = None
    if request.method == "POST":
        ip_str = request.form.get("ip")
        mask = request.form.get("mask")
        try:
            network = ipaddress.ip_network(f"{ip_str}/{mask}", strict=False)
            ip = ipaddress.IPv4Address(ip_str)

            # Определение класса IP
            first_octet = int(str(ip).split('.')[0])
            if 1 <= first_octet <= 126:
                ip_class = "A"
            elif 128 <= first_octet <= 191:
                ip_class = "B"
            elif 192 <= first_octet <= 223:
                ip_class = "C"
            elif 224 <= first_octet <= 239:
                ip_class = "D (multicast)"
            elif 240 <= first_octet <= 255:
                ip_class = "E (experimental)"
            else:
                ip_class = "Unknown"

            # Номер подсети и хоста
            subnet_number = int(ip) >> (32 - network.prefixlen)
            host_number = int(ip) & int(network.hostmask)

            result = {
                "ip": ip_str,
                "prefix": f"/{network.prefixlen} ({str(network.netmask)})",
                "subnet_mask": str(network.netmask),
                "wildcard_mask": str(network.hostmask),
                "network_address": str(network.network_address),
                "broadcast": str(network.broadcast_address) if network.prefixlen != 0 else "-",
                "hosts_count": network.num_addresses,
                "usable_hosts": max(network.num_addresses - 2, 0) if network.prefixlen != 0 else network.num_addresses,
                "first_host": str(list(network.hosts())[0]) if network.num_addresses > 2 and network.prefixlen != 0 else "-",
                "last_host": str(list(network.hosts())[-1]) if network.num_addresses > 2 and network.prefixlen != 0 else "-",
                "ip_class": ip_class,
                "subnet_number": subnet_number,
                "host_number": host_number
            }
        except Exception as e:
            result = {"error": str(e)}

    return render_template("3.html", result=result, masks=masks)

if __name__ == "__main__":
    app.run(debug=True)
