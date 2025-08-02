import streamlit as st
import pandas as pd
import requests
import ipaddress
import matplotlib.pyplot as plt

# API endpoint (adjust as needed)
API_URL = "http://backend:8000"

st.title("🌐 IPv4 Subnetting + Visualization")

supernet = st.text_input("Supernet (CIDR)", "1.1.1.0/24")

def is_ipv4_cidr(cidr: str) -> bool:
    try:
        net = ipaddress.ip_network(cidr, strict=False)
        return isinstance(net, ipaddress.IPv4Network)
    except ValueError:
        return False

if st.button("Compute"):
    if not is_ipv4_cidr(supernet):
        st.error("❌ Only IPv4 CIDR addresses are supported. Please enter a valid IPv4 subnet (e.g., 192.168.0.0/24).")
    else:
        payload = {"supernet": supernet}
        resp = requests.post(f"{API_URL}/subnet", json=payload)

        if resp.status_code != 200:
            st.error(f"Error: {resp.text}")
        else:
            subs = resp.json()
            df = pd.DataFrame(subs)
            st.subheader("Subnet Details")
            st.dataframe(df)

            st.subheader("IP Range Visualizations")
            for row in subs:
                if row["usable"] > 1:
                    fig, ax = plt.subplots(figsize=(10, 1))
                    ax.broken_barh([(0, row["usable"])], (0, 1), facecolors='tab:green')
                    ax.set_xlim(0, row["usable"])
                    ax.set_yticks([])
                    ax.set_title(f'{row["network"]}/{row["prefix"]}')
                    ax.set_xlabel(f'{row["first"]} – {row["last"]}')
                    st.pyplot(fig)
