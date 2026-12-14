import streamlit as st
from biliz.db import init_db, add_source, add_claim, list_sources, list_claims, link_claim_source, get_claim_sources, delete_source
from biliz.analysis import analyze_claim
from biliz.report import build_markdown_report
from biliz.research import search_public_web, fetch_public_page
from biliz.ai import analyze_with_ollama, ollama_status

st.set_page_config(page_title="BİLİZ | Digital Intelligence Platform", page_icon="🔎", layout="wide")
st.markdown("""
<style>
.stApp {background:#0b1020;color:#e7edf8}
[data-testid="stSidebar"] {background:#111a2e}
h1,h2,h3 {color:#dbeafe}
div[data-testid="stMetric"] {background:#121d33;padding:14px;border-radius:12px;border:1px solid #263858}
.stButton>button {border-radius:8px;border:1px solid #2563eb}
</style>
""", unsafe_allow_html=True)
init_db()
st.sidebar.title("🔎 BİLİZ")
st.sidebar.caption("Her bilginin bir izi var.")
page = st.sidebar.radio("Workspace", ["Dashboard", "Web Research", "Sources", "Claims & Analysis", "About"])
st.sidebar.divider()
st.sidebar.caption("Local-first • SQLite • Human review required")

sources = list_sources()
claims = list_claims()

if page == "Dashboard":
    st.title("BİLİZ Intelligence Workspace")
    st.write("Kaynakları düzenle, iddialarla ilişkilendir ve kanıt izlerini incele.")
    c1,c2,c3 = st.columns(3)
    c1.metric("Sources", len(sources)); c2.metric("Claims", len(claims))
    c3.metric("Linked records", sum(len(get_claim_sources(c["id"])) for c in claims))
    st.subheader("Recent sources")
    if sources:
        st.dataframe([{"Title":s["title"],"Publisher":s["publisher"],"Date":s["published_at"],"Type":s["source_type"]} for s in sources[:8]], use_container_width=True)
    else:
        st.info("Başlamak için Sources bölümünden ilk kaynağını ekle.")
    st.warning("BİLİZ otomatik doğruluk kararı vermez. Göstergeler yalnızca araştırmacıya yardımcı olur.")


elif page == "Web Research":
    st.title("Public Web Research")
    st.warning("Arama, herkese açık web sonuçlarını getirir. Sayfa içeriğini kaydetmeden önce incele. Oturum açma gerektiren, özel veya erişim kısıtlı sayfalar desteklenmez.")
    query = st.text_input("Research query", placeholder="Örn. kurumun yayımladığı resmî siber güvenlik duyuruları")
    max_results = st.slider("Maximum results", 1, 10, 5)
    if st.button("Search public web", type="primary"):
        try:
            with st.spinner("Searching public sources..."):
                st.session_state["biliz_web_results"] = search_public_web(query, max_results)
            st.success(f"{len(st.session_state['biliz_web_results'])} results found.")
        except Exception as e:
            st.error(str(e))
    for i, item in enumerate(st.session_state.get("biliz_web_results", [])):
        with st.expander(item["title"]):
            st.write(item["snippet"])
            st.caption(item["url"])
            if st.button("Fetch and add this page", key=f"fetch{i}"):
                try:
                    with st.spinner("Fetching public page..."):
                        page_data = fetch_public_page(item["url"])
                    sid = add_source(page_data["title"], page_data["content"], page_data["url"],
                                     page_data["publisher"], "", "Web page")
                    st.success(f"Page saved as source #{sid}.")
                    st.rerun()
                except Exception as e:
                    st.error(f"Could not add page: {e}")

elif page == "Sources":
    st.title("Source Intelligence")
    with st.form("source_form", clear_on_submit=True):
        title = st.text_input("Source title *")
        url = st.text_input("URL (optional)")
        publisher = st.text_input("Publisher / organization")
        published = st.text_input("Publication date (YYYY-MM-DD)")
        stype = st.selectbox("Source type", ["Article","Official document","Research paper","Official statement","Report","Other"])
        content = st.text_area("Source text / notes *", height=220)
        submitted = st.form_submit_button("Add source")
        if submitted:
            try:
                sid = add_source(title, content, url, publisher, published, stype)
                st.success(f"Source added (ID: {sid})")
                st.rerun()
            except Exception as e: st.error(str(e))
    st.subheader("Source register")
    if sources:
        for s in sources:
            with st.expander(f"#{s['id']} · {s['title']}"):
                st.write(f"**Publisher:** {s['publisher'] or '—'}  |  **Date:** {s['published_at'] or '—'}")
                st.write(f"**URL:** {s['url'] or '—'}  |  **Type:** {s['source_type']}")
                st.write(s["content"][:1800] + ("…" if len(s["content"])>1800 else ""))
                if st.button("Delete source", key=f"del{s['id']}"):
                    delete_source(s["id"]); st.rerun()
    else: st.info("Henüz kaynak eklenmedi.")

elif page == "Claims & Analysis":
    st.title("Claims & Analysis")
    with st.form("claim_form", clear_on_submit=True):
        statement = st.text_area("Claim / research question *", height=90)
        topic = st.text_input("Topic / case")
        create = st.form_submit_button("Create claim")
        if create:
            try:
                cid = add_claim(statement, topic)
                st.success(f"Claim created (ID: {cid})"); st.rerun()
            except Exception as e: st.error(str(e))
    claims = list_claims()
    if claims:
        selected_id = st.selectbox("Select claim", [c["id"] for c in claims],
                                   format_func=lambda x: next(f"#{c['id']} · {c['statement'][:85]}" for c in claims if c["id"]==x))
        selected = next(c for c in claims if c["id"] == selected_id)
        st.markdown(f"### {selected['statement']}")
        linked = get_claim_sources(selected_id)
        available = [s for s in sources if s["id"] not in {x["id"] for x in linked}]
        if available:
            choice = st.selectbox("Link a source", [s["id"] for s in available],
                                  format_func=lambda x: next(s["title"] for s in available if s["id"]==x))
            note = st.text_input("Relationship note (optional)")
            if st.button("Link source"):
                link_claim_source(selected_id, choice, note); st.rerun()
        st.subheader("Linked evidence")
        if linked:
            for s in linked:
                st.write(f"**{s['title']}** — {s['publisher'] or 'Publisher unknown'}")
        else: st.info("Bu iddiaya henüz kaynak bağlanmadı.")
        result = analyze_claim(selected["statement"], linked)
        a,b = st.columns(2)
        a.metric("Linked sources", len(linked))
        a.metric("Textual matches", len(result["textual_review"]))
        st.subheader("Source metadata indicators")
        if result["source_assessments"]:
            st.dataframe([{"Source":x["title"],"Indicator":f"{x['score']}/5","Assessment":x["label"],"Reasons":"; ".join(x["reasons"])} for x in result["source_assessments"]], use_container_width=True)
        st.subheader("Possible textual tensions / matches")
        if result["textual_review"]:
            st.dataframe([{"Source":x["title"],"Similarity":x["similarity"],"Possible tension":x["possible_tension"],"Review note":x["reason"]} for x in result["textual_review"]], use_container_width=True)
        else: st.write("No matching text detected.")
        st.caption(result["notice"])
        st.subheader("Advanced AI analysis (optional)")
        status = ollama_status()
        if status["available"]:
            st.success("Local AI engine connected. Available models: " + (", ".join(status["models"]) or "none detected"))
            model = st.text_input("Ollama model", value="qwen2.5:3b")
            if st.button("Run AI analysis"):
                try:
                    with st.spinner("Analyzing linked sources locally..."):
                        st.session_state["biliz_ai_report"] = analyze_with_ollama(
                            selected["statement"], linked, model=model)
                except Exception as e:
                    st.error(str(e))
            if st.session_state.get("biliz_ai_report"):
                st.markdown(st.session_state["biliz_ai_report"])
                st.download_button("Download AI analysis (.md)", st.session_state["biliz_ai_report"],
                                   file_name=f"biliz_ai_analysis_{selected_id}.md", mime="text/markdown")
        else:
            st.info("Local AI engine not detected. Install and start Ollama, then download a model (default: qwen2.5:3b). BİLİZ does not send your sources to a cloud AI provider.")
            st.code("ollama pull qwen2.5:3b", language="bash")
        report = build_markdown_report(selected["statement"], linked)
        st.download_button("Download intelligence report (.md)", report, file_name=f"biliz_claim_{selected_id}_report.md", mime="text/markdown")
    else: st.info("Önce bir claim / araştırma sorusu oluştur.")

else:
    st.title("About BİLİZ")
    st.subheader("Digital Intelligence Platform")
    st.write("BİLİZ, kaynakları, iddiaları ve aralarındaki ilişkileri düzenlemek için tasarlanmış yerel öncelikli bir araştırma çalışma alanıdır.")
    st.markdown("""
    **Core modules**
    - Source Intelligence — kaynak kayıtları ve metadata
    - Relation Engine — iddia-kaynak bağlantıları
    - Trust Indicators — şeffaf metadata göstergeleri
    - Contradiction Review — olası metinsel gerilimleri işaretleme
    - Intelligence Report — kaynak listeli Markdown raporu

    **Credits**
    - Project Owner & Lead Developer: Muhammed Koç
    - Contributor: Berke İspir

    **License:** MIT License
    """)
    st.info("BİLİZ bir doğruluk motoru değildir. Kaynak kalitesi göstergeleri ve metin eşleştirmeleri kesin hüküm olarak yorumlanmamalıdır.")
