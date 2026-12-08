import httpx
import streamlit as st

st.set_page_config(
    page_title="SafeMountain AI",
    page_icon="🏔️",
    layout="wide",
)

st.title("🏔️ SafeMountain AI — Тоолордун коопсуздук системасы")
st.caption("Сел, жер көчкү жана кар көчкү коркунучтарын көзөмөлдөө (FastAPI + Streamlit)")

with st.sidebar:
    st.header("Настройки")
    api_url = st.text_input("FastAPI URL", value="http://127.0.0.1:8000").rstrip("/")
    hazard_filter = st.selectbox(
        "Коркунуч түрү",
        options=["all", "mudflow", "landslide", "avalanche"],
        format_func=lambda x: {
            "all": "Баары",
            "mudflow": "Сел (mudflow)",
            "landslide": "Жер көчкү (landslide)",
            "avalanche": "Кар көчкү (avalanche)",
        }[x],
    )
    if st.button("Жаңылоо"):
        st.rerun()


def fetch_json(path: str, params: dict | None = None):
    try:
        resp = httpx.get(f"{api_url}{path}", params=params, timeout=5.0)
        resp.raise_for_status()
        return resp.json()
    except Exception as exc:
        st.error(f"API катасы ({path}): {exc}")
        return []


# 1. Активные предупреждения
st.subheader("🚨 Активдүү эскертүүлөр (Alerts)")
alerts = fetch_json("/alert/", params={"active_only": True})
if not alerts:
    st.info("Активдүү эскертүү жок.")
else:
    for alert in alerts:
        msg = f"**{alert['title']}** (Score: `{alert['risk_score']}`)\n\n{alert['message']}"
        if alert.get("recommendation"):
            msg += f"\n\n*Сунуш:* {alert['recommendation']}"
        if alert["risk_level"] in ("critical", "high"):
            st.error(msg)
        else:
            st.warning(msg)

# 2. Карта и список зон
params = {} if hazard_filter == "all" else {"hazard_type": hazard_filter}
zones = fetch_json("/zone/", params=params)

col_map, col_zones = st.columns([1.2, 1])

with col_map:
    st.subheader("🗺️ Кооптуу аймактардын картасы")
    if zones:
        map_points = [{"lat": z["lat"], "lon": z["lon"]} for z in zones]
        st.map(map_points, zoom=6)
    else:
        st.info("Картада көрсөтүү үчүн аймактар жок.")

with col_zones:
    st.subheader("📍 Аймактар жана AI анализ")
    for z in zones:
        with st.expander(f"{z['name']} — [{z['base_risk'].upper()}]", expanded=True):
            st.write(
                f"**Түрү:** `{z['hazard_type']}` | "
                f"**Эңкейиш:** {z['slope_deg']}° | "
                f"**Бийиктик:** {z['elevation_m']} м"
            )
            if z.get("description"):
                st.write(z["description"])

            if st.button("AI Тобокелдик анализи", key=f"ai_{z['id']}"):
                try:
                    res = httpx.post(
                        f"{api_url}/ai/analyze",
                        json={"zone_id": z["id"], "create_alert_if_high": False},
                        timeout=10.0,
                    )
                    res.raise_for_status()
                    data = res.json()
                    st.success(
                        f"Risk Score: {data['risk_score']} ({data['risk_level']})\n\n{data['analysis']}"
                    )
                except Exception as exc:
                    st.error(f"AI анализ катасы: {exc}")

# 3. Форма сообщения очевидца
st.divider()
st.subheader("📩 Күбөдөн билдирүү жөнөтүү")
with st.form("report_form"):
    c1, c2, c3 = st.columns(3)
    rep_type = c1.selectbox("Коркунуч түрү", ["mudflow", "landslide", "avalanche"])
    rep_lat = c2.number_input("Кеңдик (lat)", value=42.5410, format="%.4f")
    rep_lon = c3.number_input("Узундук (lon)", value=74.5020, format="%.4f")
    rep_desc = st.text_area("Сүрөттөмө", placeholder="Мисалы: Жолго таш кулады...")
    submitted = st.form_submit_button("Жөнөтүү")

    if submitted:
        if not rep_desc.strip():
            st.warning("Сүрөттөмө жазыңыз.")
        else:
            try:
                resp = httpx.post(
                    f"{api_url}/report/",
                    json={
                        "hazard_type": rep_type,
                        "lat": rep_lat,
                        "lon": rep_lon,
                        "description": rep_desc.strip(),
                    },
                    timeout=5.0,
                )
                resp.raise_for_status()
                st.success("Билдирүү ийгиликтүү сакталды!")
            except Exception as exc:
                st.error(f"Жөнөтүү катасы: {exc}")
