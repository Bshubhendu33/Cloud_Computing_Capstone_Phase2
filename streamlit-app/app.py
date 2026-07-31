"""
News Sentiment Pipeline - Streamlit dashboard
---------------------------------------------
A visual front-end for the capstone API. It calls the same public /news
endpoint the browser demo uses, and displays the articles as cards.

The Streamlit app is a CLIENT of the AWS service - it runs locally (or on
Streamlit Cloud) and calls the AWS API. It is not part of the AWS deployment.

Run it:
    pip install -r requirements.txt
    streamlit run app.py
"""

import requests
import streamlit as st

# ---------------------------------------------------------------------------
# CONFIG - paste your live API URL here (from: terraform output api_url).
# It should end with /news. You can also change it in the sidebar at runtime.
# ---------------------------------------------------------------------------
DEFAULT_API_URL = "https://xyzujc60g5.execute-api.us-east-1.amazonaws.com/news"

st.set_page_config(page_title="News Sentiment Pipeline", page_icon="📰", layout="wide")

# ---- Header ----------------------------------------------------------------
st.markdown(
    """
    <div style="padding:14px 0 6px 0;">
      <span style="font-size:13px;font-weight:700;letter-spacing:2px;color:#E8871E;">
        CLOUD COMPUTING CAPSTONE
      </span>
      <h1 style="margin:2px 0 0 0;color:#0F1E3D;">📰 News Sentiment Pipeline</h1>
      <p style="color:#6B7A8D;margin-top:2px;">
        A live front-end for our serverless AWS pipeline &mdash;
        API Gateway &rarr; Lambda &rarr; NewsAPI &rarr; DynamoDB.
      </p>
    </div>
    """,
    unsafe_allow_html=True,
)

# ---- Sidebar: controls -----------------------------------------------------
with st.sidebar:
    st.header("Controls")
    api_url = st.text_input("API endpoint", value=DEFAULT_API_URL,
                            help="Your terraform output api_url (ends with /news)")
    topic = st.text_input("Topic", value="bitcoin",
                          help="Any topic: bitcoin, tesla, ai, climate, ...")
    fetch = st.button("Fetch news", type="primary", use_container_width=True)
    st.markdown("---")
    st.caption("This dashboard calls the AWS API. The pipeline itself runs "
               "entirely on AWS, provisioned with Terraform.")


def fetch_news(url, topic):
    """Call the capstone API and return the parsed JSON."""
    resp = requests.get(url, params={"topic": topic}, timeout=15)
    resp.raise_for_status()
    return resp.json()


# ---- Main: fetch + display -------------------------------------------------
if fetch:
    if "REPLACE-ME" in api_url:
        st.warning("Paste your real API URL in the sidebar first "
                   "(run `terraform output api_url`).")
    else:
        try:
            with st.spinner(f"Calling the pipeline for '{topic}'..."):
                data = fetch_news(api_url, topic)

            # Top metrics
            c1, c2, c3 = st.columns(3)
            c1.metric("Topic", data.get("topic", topic))
            c2.metric("Articles returned", data.get("article_count", 0))
            c3.metric("Stored in", data.get("stored_in", "DynamoDB"))

            st.markdown("### Latest articles")

            articles = data.get("articles", [])
            if not articles:
                st.info("No articles came back for that topic. Try another.")
            else:
                # Two columns of article cards
                cols = st.columns(2)
                for i, art in enumerate(articles):
                    with cols[i % 2]:
                        title = art.get("title") or "(untitled)"
                        source = art.get("source") or "unknown source"
                        published = art.get("publishedAt") or ""
                        link = art.get("url") or "#"
                        st.markdown(
                            f"""
                            <div style="border:1px solid #E1E8F0;border-radius:12px;
                                        padding:16px;margin-bottom:14px;background:#FFFFFF;">
                              <div style="font-size:12px;color:#E8871E;font-weight:700;">
                                {source} &nbsp;·&nbsp; {published[:10]}
                              </div>
                              <div style="font-size:16px;font-weight:700;color:#0F1E3D;
                                          margin:6px 0;">{title}</div>
                              <a href="{link}" target="_blank"
                                 style="font-size:13px;color:#2F6FB0;">Read article ↗</a>
                            </div>
                            """,
                            unsafe_allow_html=True,
                        )

            # Show the raw JSON too - proves it's the real API response
            with st.expander("Raw API response (the JSON your endpoint returns)"):
                st.json(data)

        except requests.exceptions.Timeout:
            st.error("The API timed out. If this is the first call, it may be a "
                     "Lambda cold start - try again.")
        except requests.exceptions.RequestException as exc:
            st.error(f"Could not reach the API: {exc}")
else:
    st.info("Set a topic in the sidebar and click **Fetch news** to call the live pipeline.")
