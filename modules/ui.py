import streamlit as st

def render_header():
    st.markdown("""
        <div class='header'>
            <h1>Zatify - La Révolution Ultime</h1>
            <p>Construisez une stratégie de contenu qui domine l’univers.</p>
        </div>
    """, unsafe_allow_html=True)

def render_step_nav(steps):
    st.sidebar.subheader("Navigation Galactique")
    for step in steps:
        if st.sidebar.button(step, key=step):
            st.session_state['step'] = step
            st.rerun()

def render_keyword_viz(keywords):
    chart_data = f"""
    <canvas id="keywordChart" width="400" height="400"></canvas>
    <script>
        var ctx = document.getElementById('keywordChart').getContext('2d');
        var chart = new Chart(ctx, {{
            type: 'bar',
            data: {{
                labels: {str(keywords[:10])},
                datasets: [{{
                    label: 'Mots-clés',
                    data: {str([len(k) for k in keywords[:10]])},
                    backgroundColor: 'rgba(255, 87, 51, 0.7)',
                    borderColor: 'rgba(255, 87, 51, 1)',
                    borderWidth: 1
                }}]
            }},
            options: {{ scales: {{ y: {{ beginAtZero: true }} }} }}
        }});
    </script>
    """
    st.components.v1.html(chart_data, height=450)

def render_logs():
    st.sidebar.subheader("Logs")
    st.sidebar.write("\n".join(st.session_state['logs']))