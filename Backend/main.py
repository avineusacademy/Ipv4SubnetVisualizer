from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import ipaddress

class SubnetRequest(BaseModel):
    supernet: str

class SubnetDetails(BaseModel):
    network: str
    netmask: str
    prefix: int
    total: int
    usable: int
    first: str | None
    last: str | None
    broadcast: str

app = FastAPI()

@app.post("/subnet", response_model=list[SubnetDetails])
def do_subnet(r: SubnetRequest):
    try:
        net = ipaddress.IPv4Network(r.supernet, strict=False)
    except ValueError:
        raise HTTPException(status_code=400, detail="Only IPv4 subnets are supported.")

    total = net.num_addresses
    prefix = net.prefixlen
    net_addr = str(net.network_address)
    netmask = str(net.netmask)
    broadcast = str(net.broadcast_address)

    # Usable hosts calculation (exclude network & broadcast if prefix <= 30)
    if prefix <= 30:
        usable = total - 2
        first = str(next(net.hosts()))
        last = str(list(net.hosts())[-1])
    elif prefix == 31:
        # 31-bit subnets have 2 usable IPs (point-to-point)
        usable = 2
        hosts = list(net.hosts())
        first = str(hosts[0])
        last = str(hosts[1])
    else:
        # /32 subnet (only one IP)
        usable = 1
        first = net_addr
        last = net_addr

    return [SubnetDetails(
        network=net_addr,
        netmask=netmask,
        prefix=prefix,
        total=total,
        usable=usable,
        first=first,
        last=last,
        broadcast=broadcast
    )]
