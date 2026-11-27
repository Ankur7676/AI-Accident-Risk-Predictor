import streamlit as st
from Backend.model import predict_risk
from Backend.api_services import geocode_address, get_route  # , fetch_real_time_accidents  # optional
import folium
from streamlit_folium import st_folium


def _inject_modern_css():
    """Small helper to make the UI look more premium without touching backend logic."""
    st.markdown(
        """
        <style>
        /* Global app look */
        .stApp {
            background: radial-gradient(circle at top left, #1f2933 0, #020617 55%, #020617 100%);
            font-family: system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
        }

        /* Center the main content width a bit */
        .block-container {
            padding-top: 1.5rem;
            padding-bottom: 2rem;
            max-width: 1150px;
        }

        .hero-card {
            background: rgba(15, 23, 42, 0.85);
            border-radius: 18px;
            padding: 1.5rem 1.75rem;
            border: 1px solid rgba(148, 163, 184, 0.35);
            box-shadow: 0 18px 45px rgba(15, 23, 42, 0.9);
        }

        .hero-title {
            font-size: 1.9rem;
            font-weight: 800;
            letter-spacing: -0.03em;
            background: linear-gradient(120deg, #38bdf8, #6366f1, #ec4899);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            margin-bottom: 0.25rem;
        }

        .hero-subtitle {
            color: rgba(226, 232, 240, 0.8);
            font-size: 0.97rem;
        }

        .pill {
            display: inline-flex;
            align-items: center;
            gap: 0.4rem;
            padding: 0.15rem 0.7rem;
            border-radius: 999px;
            font-size: 0.74rem;
            text-transform: uppercase;
            letter-spacing: 0.08em;
            background: rgba(15, 118, 110, 0.2);
            color: #6ee7b7;
            border: 1px solid rgba(45, 212, 191, 0.35);
        }

        .glass-panel {
            background: rgba(15, 23, 42, 0.85);
            border-radius: 18px;
            padding: 1.3rem 1.3rem 1.1rem 1.3rem;
            border: 1px solid rgba(148, 163, 184, 0.35);
            box-shadow: 0 12px 32px rgba(15, 23, 42, 0.9);
        }

        .panel-title {
            font-size: 1rem;
            font-weight: 600;
            margin-bottom: 0.4rem;
            color: #e5e7eb;
        }

        .section-caption {
            font-size: 0.8rem;
            color: rgba(148, 163, 184, 0.9);
            margin-bottom: 0.8rem;
        }

        .risk-chip {
            display: inline-flex;
            align-items: center;
            gap: 0.4rem;
            padding: 0.3rem 0.75rem;
            border-radius: 999px;
            font-size: 0.8rem;
            font-weight: 600;
        }

        .risk-low {
            background: rgba(22, 163, 74, 0.18);
            color: #4ade80;
            border: 1px solid rgba(34, 197, 94, 0.5);
        }

        .risk-high {
            background: rgba(239, 68, 68, 0.16);
            color: #fca5a5;
            border: 1px solid rgba(248, 113, 113, 0.65);
        }

        .risk-medium {
            background: rgba(234, 179, 8, 0.18);
            color: #fde68a;
            border: 1px solid rgba(250, 204, 21, 0.6);
        }

        .metric-label {
            font-size: 0.78rem;
            color: rgba(156, 163, 175, 1);
            text-transform: uppercase;
            letter-spacing: 0.09em;
        }

        .metric-value {
            font-size: 1.25rem;
            font-weight: 700;
            color: #e5e7eb;
        }

        .metric-muted {
            font-size: 0.78rem;
            color: rgba(148, 163, 184, 0.9);
        }

        .stButton>button {
            background: linear-gradient(135deg, #38bdf8, #6366f1) !important;
            color: white !important;
            border-radius: 999px !important;
            border: 0 !important;
            padding: 0.55rem 1.4rem !important;
            font-weight: 600 !important;
            font-size: 0.96rem !important;
            box-shadow: 0 10px 25px rgba(37, 99, 235, 0.45) !important;
        }

        .stButton>button:hover {
            transform: translateY(-1px);
            box-shadow: 0 14px 30px rgba(37, 99, 235, 0.65) !important;
        }

        /* Text inputs */
        .stTextInput>div>div>input {
            border-radius: 0.9rem;
        }

        .stSelectbox>div>div>div {
            border-radius: 0.9rem;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


def render_app():
    _inject_modern_css()

    # ---------- HERO HEADER ----------
    with st.container():
        st.markdown(
            """
            <div class="hero-card">
              <div class="pill">Real-time • AI Powered • India First</div>
              <div style="display:flex;justify-content:space-between;align-items:flex-end;gap:1rem;margin-top:0.3rem;">
                <div>
                  <div class="hero-title">🚦 SafeRoute – Accident Risk Predictor</div>
                  <div class="hero-subtitle">
                    Compare routes, understand risk levels, and choose the safest way between any two Indian cities.
                  </div>
                </div>
                <div style="text-align:right;font-size:0.78rem;color:rgba(148,163,184,0.9);">
                  <div>Backend: your existing ML model</div>
                  <div>UI: refreshed, no logic changes ✅</div>
                </div>
              </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    st.write("")  # small vertical space

    # Make sure we keep the map in session_state exactly like before
    if "map_obj" not in st.session_state:
        st.session_state.map_obj = None

    # ---------- MAIN LAYOUT ----------
    left, right = st.columns([1.45, 1.0])

    # ===== LEFT = FORM =====
    with left:
        with st.container():
            st.markdown(
                """
                <div class="glass-panel">
                  <div class="panel-title">Plan your route</div>
                  <div class="section-caption">
                    Enter start & destination – we’ll geocode, run your ML model, and draw the safest route on the map.
                  </div>
                """,
                unsafe_allow_html=True,
            )

            # Use a form so the button sits nicely
            with st.form("route_form", clear_on_submit=False):
                c1, c2 = st.columns(2)
                with c1:
                    start_address = st.text_input(
                        "Start address",
                        "Mumbai, India",
                        help="Any recognisable city / area / landmark in India.",
                    )
                with c2:
                    end_address = st.text_input(
                        "Destination",
                        "Pune, India",
                        help="Where you want to go.",
                    )

                st.markdown("---")

                submit = st.form_submit_button("🚗 Predict Route Risk")

            st.markdown("</div>", unsafe_allow_html=True)  # close glass-panel

    # State to hold latest prediction info to show on right side
    latest_result = st.session_state.get("latest_result", None)

    # ===== FORM SUBMIT HANDLER (NO BACKEND CHANGE) =====
    if "clicked_once" not in st.session_state:
        st.session_state.clicked_once = False

    if submit:
        st.session_state.clicked_once = True

        start_lat, start_lon = geocode_address(start_address)
        end_lat, end_lon = geocode_address(end_address)

        if start_lat is None or end_lat is None:
            st.error("⚠️ Could not geocode one or both addresses. Please try a more specific location.")
        else:
            # same structure as your old UI
            features = {
                "Start_Lat": start_lat,
                "Start_Lng": start_lon,
                "End_Lat": end_lat,
                "End_Lng": end_lon,
                # (add extra features here if your model expects them)
            }

            pred, prob = predict_risk(features)

            # Normalise prediction
            try:
                pred_val = int(pred)
            except Exception:
                if isinstance(pred, str):
                    p = pred.lower()
                    pred_val = 2 if ("high" in p or "2" in p) else 1
                else:
                    pred_val = 1

            # Map to human text
            if pred_val <= 1:
                risk_label = "Low"
                risk_class = "risk-low"
            elif pred_val == 2:
                risk_label = "Medium"
                risk_class = "risk-medium"
            else:
                risk_label = "High"
                risk_class = "risk-high"

            prob_percent = float(max(prob)) * 100 if prob is not None else 0.0

            # Save for right-side panel + rerender
            latest_result = {
                "risk_label": risk_label,
                "risk_class": risk_class,
                "prob_percent": prob_percent,
                "pred_val": pred_val,
                "start": (start_lat, start_lon),
                "end": (end_lat, end_lon),
            }
            st.session_state.latest_result = latest_result

            # ---------- ROUTE & MAP (same backend calls) ----------
            route = get_route((start_lon, start_lat), (end_lon, end_lat))

            if route and isinstance(route, dict) and "features" in route and len(route["features"]) > 0:
                coords = route["features"][0]["geometry"]["coordinates"]  # [lon, lat]
                latlng_coords = [(c[1], c[0]) for c in coords]  # -> (lat, lon)

                # centre map at midpoint
                mid_lat = (start_lat + end_lat) / 2
                mid_lon = (start_lon + end_lon) / 2
                m = folium.Map(location=[mid_lat, mid_lon], zoom_start=7)

                color = "red" if risk_label == "High" else "orange" if risk_label == "Medium" else "green"
                folium.PolyLine(latlng_coords, color=color, weight=5).add_to(m)

                folium.Marker(
                    [start_lat, start_lon],
                    popup="Start",
                    icon=folium.Icon(color="green"),
                ).add_to(m)
                folium.Marker(
                    [end_lat, end_lon],
                    popup="End",
                    icon=folium.Icon(color="blue"),
                ).add_to(m)

                st.session_state.map_obj = m
            else:
                st.error("No route data available from routing API. Please check your API credentials or try another pair of cities.")

    # ===== RIGHT = SUMMARY =====
    with right:
        with st.container():
            st.markdown(
                """
                <div class="glass-panel">
                  <div class="panel-title">Live risk summary</div>
                  <div class="section-caption">
                    Model output & quick stats for the last prediction.
                  </div>
                """,
                unsafe_allow_html=True,
            )

            if latest_result is not None:
                st.markdown(
                    f"""
                    <div class="risk-chip {latest_result['risk_class']}">
                      <span>Overall risk:</span>
                      <span>● {latest_result['risk_label']} ({latest_result['prob_percent']:.1f}% confidence)</span>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )

                st.write("")
                m1, m2 = st.columns(2)
                with m1:
                    st.markdown('<div class="metric-label">Model class</div>', unsafe_allow_html=True)
                    st.markdown(
                        f'<div class="metric-value">{latest_result["pred_val"]}</div>',
                        unsafe_allow_html=True,
                    )
                    st.markdown(
                        '<div class="metric-muted">Higher value = higher severity class.</div>',
                        unsafe_allow_html=True,
                    )
                with m2:
                    st.markdown('<div class="metric-label">Probability</div>', unsafe_allow_html=True)
                    st.markdown(
                        f'<div class="metric-value">{latest_result["prob_percent"]:.1f}%</div>',
                        unsafe_allow_html=True,
                    )
                    st.markdown(
                        '<div class="metric-muted">Derived from your existing model logits.</div>',
                        unsafe_allow_html=True,
                    )

                st.markdown("---")
                st.markdown(
                    """
                    <span style="font-size:0.8rem;color:rgba(148,163,184,0.9);">
                    Tip: treat <strong>High</strong> risk as a strong warning – consider a different time, route,
                    or vehicle if possible.
                    </span>
                    """,
                    unsafe_allow_html=True,
                )
            else:
                if st.session_state.clicked_once:
                    st.info("Prediction failed – please check the error above and try again.")
                else:
                    st.info("Run a prediction on the left to see detailed risk metrics here.")

            st.markdown("</div>", unsafe_allow_html=True)  # close glass-panel

    # ===== MAP SECTION (ALWAYS AT BOTTOM) =====
    st.write("")
    if st.session_state.map_obj is not None:
        st.markdown("#### 🗺️ Route visualisation")
        st_folium(st.session_state.map_obj, width=1100, height=520)
    else:
        st.markdown(
            """
            <div style="margin-top:1.2rem;font-size:0.85rem;color:rgba(148,163,184,0.85);">
              No map yet – run a prediction to see the safest route drawn here.
            </div>
            """,
            unsafe_allow_html=True,
        )
