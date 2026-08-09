import streamlit as st

def apply_modern_styles():
    """Apply modern styles by loading the CSS file"""
    import os
    BASE_DIR = os.path.dirname(os.path.abspath(__file__))
    css_path = os.path.join(BASE_DIR, 'style', 'style.css')
    if not os.path.exists(css_path):
        css_path = os.path.join(os.getcwd(), 'style', 'style.css')

    if os.path.exists(css_path):
        with open(css_path, 'r', encoding='utf-8') as f:
            st.markdown(f'<style>{f.read()}</style>', unsafe_allow_html=True)
    
    # Inject specific override for Sidebar to ensure it takes precedence
    # Also inject critical global button styles here to bypass caching issues
    st.markdown("""
        <style>
             /* Sidebar customizations */
             [data-testid="stSidebar"] {
                background-color: #0e1117;
                width: 300px !important; /* Force width if needed, but hiding handle is key */
             }
             
             /* HIDE SIDEBAR RESIZE HANDLE */
             div[data-testid="stSidebar"] + div,
             .stSidebar > div:nth-child(2) {
                 display: none !important;
                 width: 0 !important;
             }
             
             /* Another variant to be safe */
             [data-testid="stSidebarUserContent"] + div {
                 display: none !important;
             }

             /* HIDE SIDEBAR HEADER BUTTONS (Collapse & etc.) */
             [data-testid="stSidebarCollapseButton"],
             div[data-testid="stSidebarHeader"] {
                 display: none !important;
             }

             
             /* FORCE Global Glass Button Styles - Including Primary */
             /* FORCE Global Glass Button Styles - Including Primary */
             .stButton > button,
             .stButton > button:focus,
             .stButton > button:active,
             .stButton > button[kind="primary"],
             .stButton > button[kind="primary"]:focus,
             .stButton > button[kind="primary"]:active,
             [data-testid="stBaseButton-secondary"],
             [data-testid="stBaseButton-primary"] {
                background: transparent !important;
                backdrop-filter: blur(16px) !important;
                -webkit-backdrop-filter: blur(16px) !important;
                border: 1px solid rgba(255, 255, 255, 0.08) !important;
                border-top: 1px solid rgba(255, 255, 255, 0.15) !important;
                border-left: 1px solid rgba(255, 255, 255, 0.15) !important;
                box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1) !important;
                color: white !important;
                border-radius: 50px !important;
                padding: 0.6rem 2.5rem !important;
                font-weight: 600 !important;
                font-family: 'Plus Jakarta Sans', sans-serif !important;
                font-style: italic !important;
                letter-spacing: 0.5px !important;
                transition: all 0.3s ease !important;
                text-transform: none !important;
            }

            .stButton > button:hover,
            .stButton > button[kind="primary"]:hover,
            [data-testid="stBaseButton-secondary"]:hover,
            [data-testid="stBaseButton-primary"]:hover {
                transform: translateY(-2px) !important;
                box-shadow: 0 8px 20px rgba(46, 134, 222, 0.2) !important;
                background: rgba(46, 134, 222, 0.15) !important;
                border-color: #2E86DE !important;
                color: white !important;
            }

            .stButton > button:active,
            .stButton > button[kind="primary"]:active {
                background: rgba(46, 134, 222, 0.25) !important;
                box-shadow: 0 4px 10px rgba(46, 134, 222, 0.1) !important;
                transform: translateY(0) !important;
            }
            
            /* Specific fix for ALL functional buttons to ensure no color fill but visible text */
            .st-key-analyze_ai_button button,
            .st-key-analyze_ai_button button[kind="primary"],
            .st-key-generate_resume_btn button,
            .st-key-generate_resume_btn button[kind="primary"],
            .st-key-search_jobs_btn button,
            .st-key-search_jobs_btn button[kind="primary"],
            .st-key-analyze_standard_button button,
            .st-key-analyze_standard_button button[kind="primary"] {
                background: rgba(255, 255, 255, 0.1) !important;
                backdrop-filter: blur(16px) !important;
                -webkit-backdrop-filter: blur(16px) !important;
                border-radius: 50px !important;
                box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1) !important;
                border: 1px solid rgba(255, 255, 255, 0.2) !important;
                color: white !important;
                transition: all 0.3s ease !important;
            }

            .st-key-analyze_ai_button button:hover,
            .st-key-generate_resume_btn button:hover,
            .st-key-search_jobs_btn button:hover,
            .st-key-analyze_standard_button button:hover {
                background: rgba(255, 255, 255, 0.2) !important;
                transform: translateY(-2px) !important;
                box-shadow: 0 6px 12px rgba(0, 0, 0, 0.2) !important;
            }
        </style>
    """, unsafe_allow_html=True)

def page_header(title, subtitle=None):
    """Render a consistent page header with modern typography"""
    st.markdown(
        f'''
        <div class="animate-fade-in">
            <h1>{title}</h1>
            {f'<p class="header-subtitle" style="font-size: 1.2rem; margin-top: -1rem; margin-bottom: 2rem; opacity: 0.8;">{subtitle}</p>' if subtitle else ''}
        </div>
        ''',
        unsafe_allow_html=True
    )

def hero_section(title, subtitle=None, description=None):
    """Render a modern hero section"""
    if description and not subtitle:
        subtitle = description
        description = None
    
    st.markdown(
        f'''
        <div class="glass-card animate-fade-in" style="text-align: center; padding: 3rem 2rem; margin-bottom: 2rem;">
            <h1 style="margin-bottom: 1rem;">{title}</h1>
            {f'<h3 style="color: var(--primary); margin-bottom: 1.5rem;">{subtitle}</h3>' if subtitle else ''}
            {f'<p style="max-width: 600px; margin: 0 auto; font-size: 1.1rem;">{description}</p>' if description else ''}
        </div>
        ''',
        unsafe_allow_html=True
    )

def feature_card(icon, title, description):
    """Render a modern feature card"""
    st.markdown(f"""
        <div class="feature-card">
            <div style="font-size: 2rem; color: var(--primary); margin-bottom: 1rem;">
                <i class="{icon}"></i>
            </div>
            <h3>{title}</h3>
            <p>{description}</p>
        </div>
    """, unsafe_allow_html=True)

def metric_card(label, value, delta=None, icon=None):
    """Render a modern metric card"""
    icon_html = f'<i class="{icon}" style="color: var(--primary); font-size: 1.5rem;"></i>' if icon else ''
    delta_html = f'<div style="color: var(--success); font-size: 0.9rem; margin-top: 0.5rem;">{delta}</div>' if delta else ''
    
    st.markdown(f"""
        <div class="metric-card">
            <div style="display: flex; justify-content: space-between; align-items: flex-start; margin-bottom: 1rem;">
                <div style="color: var(--text-secondary); font-size: 0.9rem; text-transform: uppercase; letter-spacing: 1px;">{label}</div>
                {icon_html}
            </div>
            <div style="font-size: 2rem; font-weight: 700; color: var(--text-primary);">{value}</div>
            {delta_html}
        </div>
    """, unsafe_allow_html=True)

def template_card(title, description, image_url=None):
    """Render a modern template card"""
    image_html = f'<img src="{image_url}" style="width: 100%; border-radius: 8px; margin-bottom: 1rem;" />' if image_url else ''
    
    st.markdown(f"""
        <div class="template-card">
            {image_html}
            <h3 style="font-size: 1.2rem;">{title}</h3>
            <p style="font-size: 0.9rem;">{description}</p>
            <button style="
                background: var(--primary-gradient);
                border: none;
                color: white;
                padding: 0.5rem 1rem;
                border-radius: 20px;
                cursor: pointer;
                margin-top: 1rem;
                width: 100%;
                font-weight: 600;
            ">Use Template</button>
        </div>
    """, unsafe_allow_html=True)

def feedback_card(name, feedback, rating):
    """Render a modern feedback card"""
    stars = "⭐" * int(rating)
    
    st.markdown(f"""
        <div class="feedback-card">
            <div style="display: flex; justify-content: space-between; margin-bottom: 1rem;">
                <div style="font-weight: 600; color: var(--primary);">{name}</div>
                <div>{stars}</div>
            </div>
            <p style="font-style: italic;">"{feedback}"</p>
        </div>
    """, unsafe_allow_html=True)

def loading_spinner(message="Loading..."):
    """Show a modern loading spinner"""
    st.markdown(f"""
        <div style="text-align: center; padding: 2rem;">
            <div class="spinner-border text-primary" role="status"></div>
            <p style="margin-top: 1rem; color: var(--text-secondary);">{message}</p>
        </div>
    """, unsafe_allow_html=True)

def progress_bar(value, max_value, label=None):
    """Render a modern animated progress bar"""
    percentage = (value / max_value) * 100
    label_html = f'<div style="margin-bottom: 0.5rem; display: flex; justify-content: space-between;"><span>{label}</span><span>{int(percentage)}%</span></div>' if label else ''
    
    st.markdown(f"""
        <div style="margin-bottom: 1.5rem;">
            {label_html}
            <div style="background: rgba(255,255,255,0.1); border-radius: 10px; height: 10px; overflow: hidden;">
                <div style="background: var(--primary-gradient); width: {percentage}%; height: 100%; border-radius: 10px; transition: width 1s ease;"></div>
            </div>
        </div>
    """, unsafe_allow_html=True)

def tooltip(content, tooltip_text):
    """Render content with a modern tooltip (using CSS title for simplicity in this version)"""
    st.markdown(f"""
        <div title="{tooltip_text}" style="cursor: help; display: inline-block;">
            {content}
        </div>
    """, unsafe_allow_html=True)

def alert(message, type="info"):
    """Display a modern alert message"""
    icons = {
        "info": "ℹ️",
        "success": "✅",
        "warning": "⚠️",
        "error": "❌"
    }
    colors = {
        "info": "var(--info)",
        "success": "var(--success)",
        "warning": "var(--warning)",
        "error": "var(--error)"
    }
    
    icon = icons.get(type, icons["info"])
    color = colors.get(type, colors["info"])
    
    st.markdown(f"""
        <div style="
            background: rgba(30,30,30,0.5); 
            border-left: 4px solid {color}; 
            padding: 1rem; 
            border-radius: 4px; 
            margin-bottom: 1rem; 
            display: flex; 
            align-items: center; 
            gap: 1rem;
        ">
            <span style="font-size: 1.2rem;">{icon}</span>
            <span>{message}</span>
        </div>
    """, unsafe_allow_html=True)

def render_analytics_section(resume_uploaded=False, metrics=None):
    """Render the analytics section of the dashboard"""
    if not metrics:
        metrics = {
            'views': 0,
            'downloads': 0,
            'score': 'N/A'
        }
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        metric_card("Resume Views", metrics['views'], icon="fas fa-eye")
    
    with col2:
        metric_card("Downloads", metrics['downloads'], icon="fas fa-download")
        
    with col3:
        metric_card("Profile Score", metrics['score'], icon="fas fa-chart-line")

def render_activity_section(resume_uploaded=False):
    """Render the recent activity section"""
    st.markdown("""
        <div class="glass-card" style="height: 100%;">
            <div class="section-header">
                <i class='fas fa-history'></i>
                <h3>Recent Activity</h3>
            </div>
    """, unsafe_allow_html=True)
    
    if resume_uploaded:
        st.markdown("""
            <div style="padding-left: 1rem; border-left: 2px solid var(--border-color);">
                <div style="margin-bottom: 1rem; position: relative;">
                    <div style="position: absolute; left: -1.4rem; top: 0.2rem; width: 0.8rem; height: 0.8rem; background: var(--primary); border-radius: 50%;"></div>
                    <p style="margin: 0; color: var(--text-primary);">Resume uploaded and analyzed</p>
                    <small style="color: var(--text-tertiary);">Just now</small>
                </div>
                <div style="margin-bottom: 1rem; position: relative;">
                    <div style="position: absolute; left: -1.4rem; top: 0.2rem; width: 0.8rem; height: 0.8rem; background: var(--secondary); border-radius: 50%;"></div>
                     <p style="margin: 0; color: var(--text-primary);">Generated optimization suggestions</p>
                    <small style="color: var(--text-tertiary);">Just now</small>
                </div>
                 <div style="margin-bottom: 1rem; position: relative;">
                    <div style="position: absolute; left: -1.4rem; top: 0.2rem; width: 0.8rem; height: 0.8rem; background: var(--info); border-radius: 50%;"></div>
                     <p style="margin: 0; color: var(--text-primary);">Updated profile score</p>
                    <small style="color: var(--text-tertiary);">Just now</small>
                </div>
            </div>
        """, unsafe_allow_html=True)
    else:
        st.markdown("""
            <div style="text-align: center; padding: 2rem; color: var(--text-secondary);">
                <i class='fas fa-upload' style="font-size: 2rem; margin-bottom: 1rem; opacity: 0.5;"></i>
                <p>Upload your resume to see activity</p>
            </div>
        """, unsafe_allow_html=True)
    
    st.markdown("</div>", unsafe_allow_html=True)

def render_suggestions_section(resume_uploaded=False):
    """Render the suggestions section"""
    st.markdown("""
        <div class="glass-card" style="height: 100%;">
            <div class="section-header">
                <i class='fas fa-lightbulb'></i>
                <h3>Suggestions</h3>
            </div>
    """, unsafe_allow_html=True)
    
    if resume_uploaded:
        st.markdown("""
            <ul style="list-style: none; padding: 0;">
                <li style="margin-bottom: 1rem; padding: 0.8rem; background: rgba(255,255,255,0.03); border-radius: 8px; display: flex; gap: 0.8rem;">
                    <span style="color: var(--warning);">⚠️</span>
                    <span>Add more quantifiable achievements to your experience section</span>
                </li>
                 <li style="margin-bottom: 1rem; padding: 0.8rem; background: rgba(255,255,255,0.03); border-radius: 8px; display: flex; gap: 0.8rem;">
                    <span style="color: var(--info);">ℹ️</span>
                    <span>Include relevant keywords for your target role</span>
                </li>
                 <li style="margin-bottom: 1rem; padding: 0.8rem; background: rgba(255,255,255,0.03); border-radius: 8px; display: flex; gap: 0.8rem;">
                    <span style="color: var(--success);">✅</span>
                    <span>Optimize formatting for better ATS readability</span>
                </li>
            </ul>
        """, unsafe_allow_html=True)
    else:
        st.markdown("""
            <div style="text-align: center; padding: 2rem; color: var(--text-secondary);">
                <i class='fas fa-file-alt' style="font-size: 2rem; margin-bottom: 1rem; opacity: 0.5;"></i>
                <p>Upload your resume to get suggestions</p>
            </div>
        """, unsafe_allow_html=True)
    
    st.markdown("</div>", unsafe_allow_html=True)