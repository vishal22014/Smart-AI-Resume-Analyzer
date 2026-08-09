"""
Smart Resume AI - Main Application
"""
import time
import re
from PIL import Image

from datetime import datetime
import os
from ui_components import (
    apply_modern_styles, hero_section, feature_card,
    page_header, render_analytics_section, render_activity_section,
    render_suggestions_section
)

from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.shared import Inches, Pt
from docx import Document
import io
import base64
import plotly.graph_objects as go
from streamlit_lottie import st_lottie
import requests

from config.courses import COURSES_BY_CATEGORY, RESUME_VIDEOS, get_courses_for_role, get_category_for_role
from config.job_roles import JOB_ROLES
from config.database import (
    get_database_connection, save_resume_data, save_analysis_data,
    init_database, verify_admin, log_admin_action, save_ai_analysis_data,
    get_ai_analysis_stats, reset_ai_analysis_stats, get_detailed_ai_analysis_stats
)
from utils.ai_resume_analyzer import AIResumeAnalyzer
from utils.resume_builder import ResumeBuilder
from utils.resume_analyzer import ResumeAnalyzer
import traceback
import plotly.express as px
import pandas as pd
import json
import streamlit as st
import datetime


# Set page config at the very beginning
st.set_page_config(
    page_title="Lexicon : Smart AI Resume Analyzer",
    page_icon="logo_colored.png",
    layout="wide"
)


class ResumeApp:
    def __init__(self):
        """Initialize the application"""
        if 'form_data' not in st.session_state:
            st.session_state.form_data = {
                'personal_info': {
                    'full_name': '',
                    'email': '',
                    'phone': '',
                    'location': '',
                    'linkedin': '',
                    'portfolio': ''
                },
                'summary': '',
                'experiences': [],
                'education': [],
                'projects': [],
                'skills_categories': {
                    'technical': [],
                    'soft': [],
                    'languages': [],
                    'tools': []
                }
            }

        # Initialize navigation state
        if 'page' not in st.session_state:
            st.session_state.page = 'home'

        # Initialize admin state
        if 'is_admin' not in st.session_state:
            st.session_state.is_admin = False

        self.pages = {
            "Home": self.render_home,
            "Resume Analyzer": self.render_analyzer,
            "Resume Builder": self.render_builder,
        }



        self.analyzer = ResumeAnalyzer()
        self.ai_analyzer = AIResumeAnalyzer()
        self.builder = ResumeBuilder()
        self.job_roles = JOB_ROLES

        # Initialize session state
        if 'user_id' not in st.session_state:
            st.session_state.user_id = 'default_user'
        if 'selected_role' not in st.session_state:
            st.session_state.selected_role = None

        # Initialize database
        init_database()

        # Load external CSS dynamically
        BASE_DIR = os.path.dirname(os.path.abspath(__file__))
        css_path = os.path.join(BASE_DIR, 'style', 'style.css')
        if not os.path.exists(css_path):
            css_path = os.path.join(os.getcwd(), 'style', 'style.css')

        if os.path.exists(css_path):
            with open(css_path, 'r', encoding='utf-8') as f:
                st.markdown(f'<style>{f.read()}</style>', unsafe_allow_html=True)

        # Load Google Fonts
        st.markdown("""
            <link href="https://fonts.googleapis.com/css2?family=Roboto:wght@400;500;700&family=Poppins:wght@400;500;600&display=swap" rel="stylesheet">
            <link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/5.15.4/css/all.min.css">
        """, unsafe_allow_html=True)

        if 'resume_data' not in st.session_state:
            st.session_state.resume_data = []
        if 'ai_analysis_stats' not in st.session_state:
            st.session_state.ai_analysis_stats = {
                'score_distribution': {},
                'total_analyses': 0,
                'average_score': 0
            }

    def load_lottie_url(self, url: str):
        """Load Lottie animation from URL"""
        r = requests.get(url)
        if r.status_code != 200:
            return None
        return r.json()

    def apply_global_styles(self):
        """Apply global styles"""
        # Load styles from ui_components
        apply_modern_styles()
        


    def load_image(self, image_name):
        """Load image from static directory"""
        try:
            BASE_DIR = os.path.dirname(os.path.abspath(__file__))
            image_path = os.path.join(BASE_DIR, image_name)
            if not os.path.exists(image_path):
                image_path = os.path.join(BASE_DIR, 'assets', image_name)
            if not os.path.exists(image_path):
                return None
            with open(image_path, "rb") as f:
                image_bytes = f.read()
            encoded = base64.b64encode(image_bytes).decode()
            return f"data:image/png;base64,{encoded}"
        except Exception as e:
            print(f"Error loading image {image_name}: {e}")
            return None

    def export_to_excel(self):
        """Export resume data to Excel"""
        conn = get_database_connection()

        # Get resume data with analysis
        query = """
            SELECT
                rd.name, rd.email, rd.phone, rd.linkedin, rd.github, rd.portfolio,
                rd.summary, rd.target_role, rd.target_category,
                rd.education, rd.experience, rd.projects, rd.skills,
                ra.ats_score, ra.keyword_match_score, ra.format_score, ra.section_score,
                ra.missing_skills, ra.recommendations,
                rd.created_at
            FROM resume_data rd
            LEFT JOIN resume_analysis ra ON rd.id = ra.resume_id
        """

        try:
            # Read data into DataFrame
            df = pd.read_sql_query(query, conn)

            # Create Excel writer object
            output = io.BytesIO()
            with pd.ExcelWriter(output, engine='openpyxl') as writer:
                df.to_excel(writer, index=False, sheet_name='Resume Data')

            return output.getvalue()
        except Exception as e:
            print(f"Error exporting to Excel: {str(e)}")
            return None
        finally:
            conn.close()






    def render_empty_state(self, icon, message):
        """Render an empty state with icon and message"""
        return f"""
            <div class="glass-card" style='text-align: center; padding: 3rem; color: var(--text-secondary);'>
                <i class='{icon}' style='font-size: 3rem; margin-bottom: 1.5rem; color: var(--primary); opacity: 0.8;'></i>
                <p style='margin: 0; font-size: 1.1rem;'>{message}</p>
            </div>
        """

    def analyze_resume(self, resume_text):
        """Analyze resume and store results"""
        analytics = self.analyzer.analyze_resume(resume_text)
        st.session_state.analytics_data = analytics
        return analytics

    def handle_resume_upload(self):
        """Handle resume upload and analysis"""
        uploaded_file = st.file_uploader(
            "Upload your resume", type=['pdf', 'docx'])

        if uploaded_file is not None:
            try:
                # Extract text from resume
                if uploaded_file.type == "application/pdf":
                    resume_text = extract_text_from_pdf(uploaded_file)
                else:
                    resume_text = extract_text_from_docx(uploaded_file)

                # Store resume data
                st.session_state.resume_data = {
                    'filename': uploaded_file.name,
                    'content': resume_text,
                    'upload_time': datetime.now().isoformat()
                }

                # Analyze resume
                analytics = self.analyze_resume(resume_text)

                return True
            except Exception as e:
                st.error(f"Error processing resume: {str(e)}")
                return False
        return False

    def render_builder(self):
        st.markdown(
            '''
            <div class="animate-fade-in" style="display: flex; flex-direction: column; align-items: center; margin-bottom: 2rem; padding: 1rem 0;">
                <h1 style="margin-bottom: 0.2rem; text-align: center;">Resume Builder 📝</h1>
                <p style="margin-top: 0; font-size: 1.1rem; color: #B0B8C4; text-align: center; transform: translateX(-1.5rem);">
                    Create your professional resume
                </p>
            </div>
            ''',
            unsafe_allow_html=True
        )

        # Template selection
        template_options = ["Modern", "Professional", "Minimal", "Creative"]
        selected_template = st.selectbox(
            "Select Resume Template", template_options)
        
        st.markdown(f"""
        <div class="glass-card" style="padding: 1rem; margin-top: 1rem; display: flex; align-items: center; gap: 0.5rem;">
            <i class="fas fa-palette" style="color: var(--primary); font-size: 1.2rem;"></i>
            <span style="color: var(--text-primary); font-weight: 500;">Currently using: {selected_template} Template</span>
        </div>
        """, unsafe_allow_html=True)

        # Personal Information
        st.markdown("""
        <h3 style='text-align: center; margin-bottom: 10px; padding-bottom: 0;'>Personal Information</h3>
        <div style="height: 2px; width: 100%; background: linear-gradient(to right, transparent, rgba(255, 255, 255, 0.3), transparent); box-shadow: 0 0 10px rgba(255, 255, 255, 0.1); margin-bottom: 20px;"></div>
        """, unsafe_allow_html=True)

        col1, col2 = st.columns(2)
        with col1:
            # Get existing values from session state
            existing_name = st.session_state.form_data['personal_info']['full_name']
            existing_email = st.session_state.form_data['personal_info']['email']
            existing_phone = st.session_state.form_data['personal_info']['phone']

            # Input fields with existing values
            full_name = st.text_input("Full Name", value=existing_name)
            email = st.text_input(
    "Email",
    value=existing_email,
     key="email_input")
            phone = st.text_input("Phone", value=existing_phone)

            # Immediately update session state after email input
            if 'email_input' in st.session_state:
                st.session_state.form_data['personal_info']['email'] = st.session_state.email_input

        with col2:
            # Get existing values from session state
            existing_location = st.session_state.form_data['personal_info']['location']
            existing_linkedin = st.session_state.form_data['personal_info']['linkedin']
            existing_portfolio = st.session_state.form_data['personal_info']['portfolio']

            # Input fields with existing values
            location = st.text_input("Location", value=existing_location)
            linkedin = st.text_input("LinkedIn URL", value=existing_linkedin)
            portfolio = st.text_input(
    "Portfolio Website", value=existing_portfolio)

        # Update personal info in session state
        st.session_state.form_data['personal_info'] = {
            'full_name': full_name,
            'email': email,
            'phone': phone,
            'location': location,
            'linkedin': linkedin,
            'portfolio': portfolio
        }

        # Professional Summary
        st.markdown("""
        <h3 style='text-align: center; margin-bottom: 10px; padding-bottom: 0;'>Professional Summary</h3>
        <div style="height: 2px; width: 100%; background: linear-gradient(to right, transparent, rgba(255, 255, 255, 0.3), transparent); box-shadow: 0 0 10px rgba(255, 255, 255, 0.1); margin-bottom: 20px;"></div>
        """, unsafe_allow_html=True)
        summary = st.text_area("Professional Summary", value=st.session_state.form_data.get('summary', ''), height=150,
                             help="Write a brief summary highlighting your key skills and experience")

        # Experience Section
        st.markdown("""
        <h3 style='text-align: center; margin-bottom: 10px; padding-bottom: 0;'>Work Experience</h3>
        <div style="height: 2px; width: 100%; background: linear-gradient(to right, transparent, rgba(255, 255, 255, 0.3), transparent); box-shadow: 0 0 10px rgba(255, 255, 255, 0.1); margin-bottom: 20px;"></div>
        """, unsafe_allow_html=True)
        if 'experiences' not in st.session_state.form_data:
            st.session_state.form_data['experiences'] = []

        if st.button("Add Experience", icon=":material/add:"):
            st.session_state.form_data['experiences'].append({
                'company': '',
                'position': '',
                'start_date': '',
                'end_date': '',
                'description': '',
                'responsibilities': [],
                'achievements': []
            })

        for idx, exp in enumerate(st.session_state.form_data['experiences']):
            with st.expander(f"Experience {idx + 1}", expanded=True):
                col1, col2 = st.columns(2)
                with col1:
                    exp['company'] = st.text_input(
    "Company Name",
    key=f"company_{idx}",
    value=exp.get(
        'company',
         ''))
                    exp['position'] = st.text_input(
    "Position", key=f"position_{idx}", value=exp.get(
        'position', ''))
                with col2:
                    exp['start_date'] = st.text_input(
    "Start Date", key=f"start_date_{idx}", value=exp.get(
        'start_date', ''))
                    exp['end_date'] = st.text_input(
    "End Date", key=f"end_date_{idx}", value=exp.get(
        'end_date', ''))

                exp['description'] = st.text_area("Role Overview", key=f"desc_{idx}",
                                                value=exp.get(
                                                    'description', ''),
                                                help="Brief overview of your role and impact")

                # Responsibilities
                st.markdown("##### Key Responsibilities")
                resp_text = st.text_area("Enter responsibilities (one per line)",
                                       key=f"resp_{idx}",
                                       value='\n'.join(
                                           exp.get('responsibilities', [])),
                                       height=100,
                                       help="List your main responsibilities, one per line")
                exp['responsibilities'] = [r.strip()
                                                   for r in resp_text.split('\n') if r.strip()]

                # Achievements
                st.markdown("##### Key Achievements")
                achv_text = st.text_area("Enter achievements (one per line)",
                                       key=f"achv_{idx}",
                                       value='\n'.join(
                                           exp.get('achievements', [])),
                                       height=100,
                                       help="List your notable achievements, one per line")
                exp['achievements'] = [a.strip()
                                               for a in achv_text.split('\n') if a.strip()]

                if st.button("Remove Experience", icon=":material/delete:", key=f"remove_exp_{idx}"):
                    st.session_state.form_data['experiences'].pop(idx)
                    st.rerun()

        # Projects Section
        st.markdown("""
        <h3 style='text-align: center; margin-bottom: 10px; padding-bottom: 0;'>Projects</h3>
        <div style="height: 2px; width: 100%; background: linear-gradient(to right, transparent, rgba(255, 255, 255, 0.3), transparent); box-shadow: 0 0 10px rgba(255, 255, 255, 0.1); margin-bottom: 20px;"></div>
        """, unsafe_allow_html=True)
        if 'projects' not in st.session_state.form_data:
            st.session_state.form_data['projects'] = []

        if st.button("Add Project", icon=":material/add:"):
            st.session_state.form_data['projects'].append({
                'name': '',
                'technologies': '',
                'description': '',
                'responsibilities': [],
                'achievements': [],
                'link': ''
            })

        for idx, proj in enumerate(st.session_state.form_data['projects']):
            with st.expander(f"Project {idx + 1}", expanded=True):
                proj['name'] = st.text_input(
    "Project Name",
    key=f"proj_name_{idx}",
    value=proj.get(
        'name',
         ''))
                proj['technologies'] = st.text_input("Technologies Used", key=f"proj_tech_{idx}",
                                                   value=proj.get(
                                                       'technologies', ''),
                                                   help="List the main technologies, frameworks, and tools used")

                proj['description'] = st.text_area("Project Overview", key=f"proj_desc_{idx}",
                                                 value=proj.get(
                                                     'description', ''),
                                                 help="Brief overview of the project and its goals")

                # Project Responsibilities
                st.markdown("##### Key Responsibilities")
                proj_resp_text = st.text_area("Enter responsibilities (one per line)",
                                            key=f"proj_resp_{idx}",
                                            value='\n'.join(
                                                proj.get('responsibilities', [])),
                                            height=100,
                                            help="List your main responsibilities in the project")
                proj['responsibilities'] = [r.strip()
                                                    for r in proj_resp_text.split('\n') if r.strip()]

                # Project Achievements
                st.markdown("##### Key Achievements")
                proj_achv_text = st.text_area("Enter achievements (one per line)",
                                            key=f"proj_achv_{idx}",
                                            value='\n'.join(
                                                proj.get('achievements', [])),
                                            height=100,
                                            help="List the project's key achievements and your contributions")
                proj['achievements'] = [a.strip()
                                                for a in proj_achv_text.split('\n') if a.strip()]

                proj['link'] = st.text_input("Project Link (optional)", key=f"proj_link_{idx}",
                                           value=proj.get('link', ''),
                                           help="Link to the project repository, demo, or documentation")

                if st.button("Remove Project", icon=":material/delete:", key=f"remove_proj_{idx}"):
                    st.session_state.form_data['projects'].pop(idx)
                    st.rerun()

        # Education Section
        st.markdown("""
        <h3 style='text-align: center; margin-bottom: 10px; padding-bottom: 0;'>Education</h3>
        <div style="height: 2px; width: 100%; background: linear-gradient(to right, transparent, rgba(255, 255, 255, 0.3), transparent); box-shadow: 0 0 10px rgba(255, 255, 255, 0.1); margin-bottom: 20px;"></div>
        """, unsafe_allow_html=True)
        if 'education' not in st.session_state.form_data:
            st.session_state.form_data['education'] = []

        if st.button("Add Education", icon=":material/add:"):
            st.session_state.form_data['education'].append({
                'school': '',
                'degree': '',
                'field': '',
                'graduation_date': '',
                'gpa': '',
                'achievements': []
            })

        for idx, edu in enumerate(st.session_state.form_data['education']):
            with st.expander(f"Education {idx + 1}", expanded=True):
                col1, col2 = st.columns(2)
                with col1:
                    edu['school'] = st.text_input(
    "School/University",
    key=f"school_{idx}",
    value=edu.get(
        'school',
         ''))
                    edu['degree'] = st.text_input(
    "Degree", key=f"degree_{idx}", value=edu.get(
        'degree', ''))
                with col2:
                    edu['field'] = st.text_input(
    "Field of Study",
    key=f"field_{idx}",
    value=edu.get(
        'field',
         ''))
                    edu['graduation_date'] = st.text_input("Graduation Date", key=f"grad_date_{idx}",
                                                         value=edu.get('graduation_date', ''))

                edu['gpa'] = st.text_input(
    "GPA (optional)",
    key=f"gpa_{idx}",
    value=edu.get(
        'gpa',
         ''))

                # Educational Achievements
                st.markdown("##### Achievements & Activities")
                edu_achv_text = st.text_area("Enter achievements (one per line)",
                                           key=f"edu_achv_{idx}",
                                           value='\n'.join(
                                               edu.get('achievements', [])),
                                           height=100,
                                           help="List academic achievements, relevant coursework, or activities")
                edu['achievements'] = [a.strip()
                                               for a in edu_achv_text.split('\n') if a.strip()]

                if st.button("Remove Education", icon=":material/delete:", key=f"remove_edu_{idx}"):
                    st.session_state.form_data['education'].pop(idx)
                    st.rerun()

        # Skills Section
        st.markdown("""
        <h3 style='text-align: center; margin-bottom: 10px; padding-bottom: 0;'>Skills</h3>
        <div style="height: 2px; width: 100%; background: linear-gradient(to right, transparent, rgba(255, 255, 255, 0.3), transparent); box-shadow: 0 0 10px rgba(255, 255, 255, 0.1); margin-bottom: 20px;"></div>
        """, unsafe_allow_html=True)
        if 'skills_categories' not in st.session_state.form_data:
            st.session_state.form_data['skills_categories'] = {
                'technical': [],
                'soft': [],
                'languages': [],
                'tools': []
            }

        col1, col2 = st.columns(2)
        with col1:
            tech_skills = st.text_area("Technical Skills (one per line)",
                                     value='\n'.join(
    st.session_state.form_data['skills_categories']['technical']),
                                     height=150,
                                     help="Programming languages, frameworks, databases, etc.")
            st.session_state.form_data['skills_categories']['technical'] = [
                s.strip() for s in tech_skills.split('\n') if s.strip()]

            soft_skills = st.text_area("Soft Skills (one per line)",
                                     value='\n'.join(
    st.session_state.form_data['skills_categories']['soft']),
                                     height=150,
                                     help="Leadership, communication, problem-solving, etc.")
            st.session_state.form_data['skills_categories']['soft'] = [
                s.strip() for s in soft_skills.split('\n') if s.strip()]

        with col2:
            languages = st.text_area("Languages (one per line)",
                                   value='\n'.join(
    st.session_state.form_data['skills_categories']['languages']),
                                   height=150,
                                   help="Programming or human languages with proficiency level")
            st.session_state.form_data['skills_categories']['languages'] = [
                l.strip() for l in languages.split('\n') if l.strip()]

            tools = st.text_area("Tools & Technologies (one per line)",
                               value='\n'.join(
    st.session_state.form_data['skills_categories']['tools']),
                               height=150,
                               help="Development tools, software, platforms, etc.")
            st.session_state.form_data['skills_categories']['tools'] = [
                t.strip() for t in tools.split('\n') if t.strip()]

        # Update form data in session state
        st.session_state.form_data.update({
            'summary': summary
        })

        # Generate Resume button
        col1, col2, col3 = st.columns([1, 1, 1])
        with col2:
            generate_clicked = st.button("Generate Resume", icon=":material/description:", type="primary", key="generate_resume_btn", use_container_width=True)
            
        if generate_clicked:
            print("Validating form data...")
            print(f"Session state form data: {st.session_state.form_data}")
            print(f"Email input value: {st.session_state.get('email_input', '')}")
    

            # Get the current values from form
            current_name = st.session_state.form_data['personal_info']['full_name'].strip(
            )
            current_email = st.session_state.email_input if 'email_input' in st.session_state else ''

            print(f"Current name: {current_name}")
            print(f"Current email: {current_email}")

            # Validate required fields
            if not current_name:
                st.error("⚠️ Please enter your full name.")
                return

            if not current_email:
                st.error("⚠️ Please enter your email address.")
                return

            # Update email in form data one final time
            st.session_state.form_data['personal_info']['email'] = current_email

            try:
                print("Preparing resume data...")
                # Prepare resume data with current form values
                resume_data = {
                    "personal_info": st.session_state.form_data['personal_info'],
                    "summary": st.session_state.form_data.get('summary', '').strip(),
                    "experience": st.session_state.form_data.get('experiences', []),
                    "education": st.session_state.form_data.get('education', []),
                    "projects": st.session_state.form_data.get('projects', []),
                    "skills": st.session_state.form_data.get('skills_categories', {
                        'technical': [],
                        'soft': [],
                        'languages': [],
                        'tools': []
                    }),
                    "template": selected_template
                }

                print(f"Resume data prepared: {resume_data}")

                try:
                    # Generate resume
                    resume_buffer = self.builder.generate_resume(resume_data)
                    if resume_buffer:
                        try:
                            # Save resume data to database
                            save_resume_data(resume_data)

                            # Offer the resume for download
                            st.success("✅ Resume generated successfully!")

                            st.download_button(
                                label="Download Resume 📥",
                                data=resume_buffer,
                                file_name=f"{current_name.replace(' ', '_')}_resume.docx",
                                mime="application/vnd.openxmlformats-officedocument.wordprocessingml.document"
                            )
                        except Exception as db_error:
                            print(f"Warning: Failed to save to database: {str(db_error)}")
                            # Still allow download even if database save fails
                            st.warning(
                                "⚠️ Resume generated but couldn't be saved to database")
                            
                            st.download_button(
                                label="Download Resume 📥",
                                data=resume_buffer,
                                file_name=f"{current_name.replace(' ', '_')}_resume.docx",
                                mime="application/vnd.openxmlformats-officedocument.wordprocessingml.document"
                            )
                    else:
                        st.error(
                            "❌ Failed to generate resume. Please try again.")
                        print("Resume buffer was None")
                except Exception as gen_error:
                    print(f"Error during resume generation: {str(gen_error)}")
                    print(f"Full traceback: {traceback.format_exc()}")
                    st.error(f"❌ Error generating resume: {str(gen_error)}")

            except Exception as e:
                print(f"Error preparing resume data: {str(e)}")
                print(f"Full traceback: {traceback.format_exc()}")
                st.error(f"❌ Error preparing resume data: {str(e)}")



    def render_analyzer(self):
        """Render the resume analyzer page"""
        apply_modern_styles()

        st.markdown(
            '''
            <div class="animate-fade-in" style="text-align: center; margin-bottom: 2rem; padding-top: 0;">
                <h1 style="margin-top: 0; margin-bottom: 1rem;">Lexicon : Smart AI Resume Analyzer</h1>
                <p style="max-width: 800px; margin: 0 auto; font-size: 1.1rem; color: #B0B8C4;">
                    Transform your career with AI-powered resume analysis and building. Get personalized insights and create professional resumes that stand out.
                </p>
            </div>
            ''',
            unsafe_allow_html=True
        )

        # Create tabs for Normal Analyzer and AI Analyzer
        analyzer_tabs = st.tabs(["Standard Analyzer", "AI Analyzer"])

        with analyzer_tabs[0]:
            # Job Role Selection
            categories = list(self.job_roles.keys())
            
            col1, col2 = st.columns(2)
            with col1:
                selected_category = st.selectbox("Target Industry", categories, key="standard_category")

            with col2:
                roles = list(self.job_roles[selected_category].keys())
                selected_role = st.selectbox("Target Role", roles, key="standard_role")

            role_info = self.job_roles[selected_category][selected_role]

            # Display role information
            st.markdown(f"""
            <div style='display: grid; grid-template-columns: 1fr 1fr; gap: 20px; margin: 10px 0;'>
                <div class='glass-card' style='margin: 0; height: 100%; border-radius: 24px;'>
                    <h3 style='color: var(--primary); margin-bottom: 0.5rem; margin-top: 0;'>{selected_role}</h3>
                    <p style='margin-bottom: 0;'>{role_info['description']}</p>
                </div>
                <div class='glass-card' style='margin: 0; height: 100%; border-radius: 24px;'>
                    <h4 style='color: var(--text-primary); margin-bottom: 0.5rem; margin-top: 0;'>Required Skills:</h4>
                    <p style='color: var(--text-secondary); margin-bottom: 0;'>{', '.join(role_info['required_skills'])}</p>
                </div>
            </div>
            """, unsafe_allow_html=True)

            # File Upload
            uploaded_file = st.file_uploader(
    "Upload your resume", type=[
        'pdf', 'docx'], key="standard_file")

            if not uploaded_file:
                # Display empty state with a prominent upload button
                st.markdown(
                    self.render_empty_state(
                    "fas fa-cloud-upload-alt",
                    "Upload your resume to get started with standard analysis"
                    ),
                    unsafe_allow_html=True
                )
                # Add a prominent upload button
                col1, col2, col3 = st.columns([1, 2, 1])
                with col2:
                    st.markdown("""
                    <style>
                    .upload-button {
                        background: linear-gradient(90deg, #4b6cb7, #182848);
                        color: white;
                        border: none;
                        border-radius: 10px;
                        padding: 15px 25px;
                        font-size: 18px;
                        font-weight: bold;
                        cursor: pointer;
                        width: 100%;
                        text-align: center;
                        margin: 20px 0;
                        box-shadow: 0 4px 10px rgba(0,0,0,0.2);
                        transition: all 0.3s ease;
                    }
                    .upload-button:hover {
                        transform: translateY(-3px);
                        box-shadow: 0 6px 15px rgba(0,0,0,0.3);
                    }

                    """, unsafe_allow_html=True)

            if uploaded_file:
                # Add custom CSS for the analyze button


                # Add a prominent analyze button - remove container wrapper as we target key directly
                analyze_standard = st.button("Analyze My Resume", 
                                    icon=":material/search:",
                                    type="primary",
                                    use_container_width=True,
                                    key="analyze_standard_button")

                if analyze_standard:
                    with st.spinner("Analyzing your document..."):
                        # Get file content
                        text = ""
                        try:
                            if uploaded_file.type == "application/pdf":
                                try:
                                    text = self.analyzer.extract_text_from_pdf(uploaded_file)
                                except Exception as pdf_error:
                                    st.error(f"PDF extraction failed: {str(pdf_error)}")
                                    st.info("Trying alternative PDF extraction method...")
                                    # Try AI analyzer as backup
                                    try:
                                        text = self.ai_analyzer.extract_text_from_pdf(uploaded_file)
                                    except Exception as backup_error:
                                        st.error(f"All PDF extraction methods failed: {str(backup_error)}")
                                        return
                            elif uploaded_file.type == "application/vnd.openxmlformats-officedocument.wordprocessingml.document":
                                try:
                                    text = self.analyzer.extract_text_from_docx(uploaded_file)
                                except Exception as docx_error:
                                    st.error(f"DOCX extraction failed: {str(docx_error)}")
                                    # Try AI analyzer as backup
                                    try:
                                        text = self.ai_analyzer.extract_text_from_docx(uploaded_file)
                                    except Exception as backup_error:
                                        st.error(f"All DOCX extraction methods failed: {str(backup_error)}")
                                        return
                            else:
                                text = uploaded_file.getvalue().decode()
                                
                            if not text or text.strip() == "":
                                st.error("Could not extract any text from the uploaded file. Please try a different file.")
                                return
                        except Exception as e:
                            st.error(f"Error reading file: {str(e)}")
                            return

                        # Analyze the document
                        analysis = self.analyzer.analyze_resume({'raw_text': text}, role_info)
                        
                        # Check if analysis returned an error
                        if 'error' in analysis:
                            st.error(analysis['error'])
                            return

                        # Save resume data to database
                        resume_data = {
                            'personal_info': {
                                'name': analysis.get('name', ''),
                                'email': analysis.get('email', ''),
                                'phone': analysis.get('phone', ''),
                                'linkedin': analysis.get('linkedin', ''),
                                'github': analysis.get('github', ''),
                                'portfolio': analysis.get('portfolio', '')
                            },
                            'summary': analysis.get('summary', ''),
                            'target_role': selected_role,
                            'target_category': selected_category,
                            'education': analysis.get('education', []),
                            'experience': analysis.get('experience', []),
                            'projects': analysis.get('projects', []),
                            'skills': analysis.get('skills', []),
                            'template': ''
                        }

                        # Save to database
                        try:
                            resume_id = save_resume_data(resume_data)

                            # Save analysis data
                            analysis_data = {
                                'resume_id': resume_id,
                                'ats_score': analysis['ats_score'],
                                'keyword_match_score': analysis['keyword_match']['score'],
                                'format_score': analysis['format_score'],
                                'section_score': analysis['section_score'],
                                'missing_skills': ','.join(analysis['keyword_match']['missing_skills']),
                                'recommendations': ','.join(analysis['suggestions'])
                            }
                            save_analysis_data(resume_id, analysis_data)
                            st.markdown("""
                            <div style="background: rgba(46, 134, 222, 0.1); border: 1px solid rgba(46, 134, 222, 0.2); border-radius: 8px; padding: 12px 16px; margin: 10px 0; display: flex; align-items: center;">
                                <i class="fas fa-check-circle" style="color: #2ecc71; margin-right: 10px; font-size: 1.1rem;"></i>
                                <span style="color: var(--text-primary);">Resume data saved successfully!</span>
                            </div>
                            """, unsafe_allow_html=True)
                        except Exception as e:
                            st.error(f"Error saving to database: {str(e)}")
                            print(f"Database error: {e}")

                        # Show results based on document type
                        if analysis.get('document_type') != 'resume':
                            st.error(f"⚠️ This appears to be a {analysis['document_type']} document, not a resume!")
                            st.warning(
                                "Please upload a proper resume for ATS analysis.")
                            return
                        # Display results in a modern card layout
                    with st.container(key="report_wrapper"):
                        col1, col2 = st.columns(2)

                        with col1:
                            with st.container(key="inner_card_ats"):
                                # ATS Score Card with circular progress
                                st.markdown("""
                                <div style="margin-bottom: 2rem;">
                                    <h2 style="margin-bottom: 10px; padding-bottom: 0;">ATS Compatibility Score</h2>
                                    <div style="height: 2px; width: 100%; background: linear-gradient(to right, transparent, rgba(255, 255, 255, 0.3), transparent); box-shadow: 0 0 10px rgba(255, 255, 255, 0.1); margin-bottom: 20px;"></div>
                                    <div style="position: relative; width: 150px; height: 150px; margin: 0 auto;">
                                        <div style="
                                            position: absolute;
                                            width: 150px;
                                            height: 150px;
                                            border-radius: 50%;
                                            background: conic-gradient(
                                                var(--primary) 0% {score}%,
                                                #2c2c2c {score}% 100%
                                            );
                                            display: flex;
                                            align-items: center;
                                            justify-content: center;
                                        ">
                                            <div style="
                                                width: 120px;
                                                height: 120px;
                                                background: #1a1a1a;
                                                border-radius: 50%;
                                                display: flex;
                                                align-items: center;
                                                justify-content: center;
                                                font-size: 24px;
                                                font-weight: bold;
                                                color: {color};
                                            ">
                                                {score}
                                            </div>
                                        </div>
                                    </div>
                                    <div style="text-align: center; margin-top: 10px;">
                                        <span style="
                                            font-size: 1.2em;
                                            color: {color};
                                            font-weight: bold;
                                        ">
                                            {status}
                                        </span>
                                    </div>
                                """.format(
                                    score=analysis['ats_score'],
                                    color='var(--text-primary)',
                                    status='Excellent' if analysis['ats_score'] >= 80 else 'Good' if analysis[
                                        'ats_score'] >= 60 else 'Needs Improvement'
                                ), unsafe_allow_html=True)
    
                                st.markdown("</div>", unsafe_allow_html=True)

                            # self.display_analysis_results(analysis_results)

                            with st.container(key="inner_card_skills"):
                                # Skills Match Card
                                st.markdown("""
                                <div style="margin-bottom: 2rem;">
                                    <h2 style="margin-bottom: 10px; padding-bottom: 0;">Skills Alignment</h2>
                                    <div style="height: 2px; width: 100%; background: linear-gradient(to right, transparent, rgba(255, 255, 255, 0.3), transparent); box-shadow: 0 0 10px rgba(255, 255, 255, 0.1); margin-bottom: 20px;"></div>
                                """, unsafe_allow_html=True)
    
                                st.metric(
                                    "Keyword Match", f"{int(analysis.get('keyword_match', {}).get('score', 0))}%")
    
                                if analysis['keyword_match']['missing_skills']:
                                    st.markdown("#### Missing Skills:")
                                    for skill in analysis['keyword_match']['missing_skills']:
                                        st.markdown(f"- {skill}")
    
                                st.markdown("</div>", unsafe_allow_html=True)

                            with st.container(key="inner_card_recommended_keywords"):
                                # Recommended Keywords Card
                                st.markdown("""
                                <div style="margin-bottom: 2rem;">
                                    <h2 style="margin-bottom: 10px; padding-bottom: 0;">Recommended Keywords</h2>
                                    <div style="height: 2px; width: 100%; background: linear-gradient(to right, transparent, rgba(255, 255, 255, 0.3), transparent); box-shadow: 0 0 10px rgba(255, 255, 255, 0.1); margin-bottom: 20px;"></div>
                                """, unsafe_allow_html=True)
                                
                                recommended_missing = analysis.get('recommended_match', {}).get('missing_skills', [])
                                if recommended_missing:
                                    st.markdown("<p style='color: var(--text-secondary); margin-bottom: 15px;'>Boost your resume by including these high-impact role-specific keywords:</p>", unsafe_allow_html=True)
                                    pills_html = "<div style='display: flex; flex-wrap: wrap; gap: 8px;'>"
                                    for skill in recommended_missing[:12]:
                                        pills_html += f"<span style='background: rgba(46, 134, 222, 0.15); color: #60A5FA; padding: 4px 12px; border-radius: 12px; font-size: 0.9em; border: 1px solid rgba(46, 134, 222, 0.3);'>{skill}</span>"
                                    pills_html += "</div>"
                                    st.markdown(pills_html, unsafe_allow_html=True)
                                else:
                                    st.markdown("<p style='color: #2ecc71;'><i class='fas fa-check-circle'></i> Great job! You have included all recommended keywords for this role.</p>", unsafe_allow_html=True)
                                    
                                st.markdown("</div>", unsafe_allow_html=True)

                            with st.container(key="inner_card_readability"):
                                readability = analysis.get('readability', {})
                                level = readability.get('reading_level', 'Unknown')
                                level_color = "#2ecc71" if level == "Professional" else ("#e74c3c" if level == "Too Complex" else "#f1c40f")
                                
                                pronouns_count = readability.get('pronouns_count', 0)
                                
                                if pronouns_count > 0:
                                    tone_alert_html = f"""
<div style="background: rgba(245, 158, 11, 0.1); border-left: 4px solid #F59E0B; padding: 10px 15px; border-radius: 4px; margin-top: 5px;">
<span style="color: #F59E0B; display: flex; align-items: center;">
<i class="fas fa-exclamation-triangle" style="margin-right: 8px;"></i>
<strong>Tone Alert:&nbsp;</strong> <span style="color: var(--text-secondary); margin-left: 5px;">Found {pronouns_count} first-person pronoun(s). Resumes should typically avoid words like "I", "me", "my".</span>
</span>
</div>
"""
                                else:
                                    tone_alert_html = f"""
<div style="background: rgba(46, 204, 113, 0.1); border-left: 4px solid #2ecc71; padding: 10px 15px; border-radius: 4px; margin-top: 5px;">
<span style="color: #2ecc71; display: flex; align-items: center;">
<i class="fas fa-check-circle" style="margin-right: 8px;"></i>
<strong>Tone Check Passed:&nbsp;</strong> Excellent professional tone with no first-person pronouns detected.
</span>
</div>
"""
                                
                                final_html = f"""
<div style="margin-bottom: 2rem;">
<h2 style="margin-bottom: 10px; padding-bottom: 0;">Readability & Tone</h2>
<div style="height: 2px; width: 100%; background: linear-gradient(to right, transparent, rgba(255, 255, 255, 0.3), transparent); box-shadow: 0 0 10px rgba(255, 255, 255, 0.1); margin-bottom: 20px;"></div>
<div style="display: flex; flex-direction: column; gap: 15px;">
<div style="display: flex; justify-content: space-between; align-items: center; background: rgba(255,255,255,0.05); padding: 10px 15px; border-radius: 8px;">
<span style="color: var(--text-secondary);"><i class="fas fa-file-word" style="margin-right: 8px; color: var(--primary);"></i>Word Count</span>
<span style="font-weight: bold; color: var(--text-primary);">{readability.get('word_count', 0)} words</span>
</div>
<div style="display: flex; justify-content: space-between; align-items: center; background: rgba(255,255,255,0.05); padding: 10px 15px; border-radius: 8px;">
<span style="color: var(--text-secondary);"><i class="fas fa-book-reader" style="margin-right: 8px; color: var(--primary);"></i>Reading Level</span>
<span style="font-weight: bold; color: {level_color};">{level}</span>
</div>
{tone_alert_html}
</div>
</div>
"""
                                st.markdown(final_html, unsafe_allow_html=True)

                        with col2:
                            with st.container(key="inner_card_format"):
                                # Format Score Card
                                st.markdown("""
                                <div style="margin-bottom: 2rem;">
                                    <h2 style="margin-bottom: 10px; padding-bottom: 0;">Document Structure Analysis</h2>
                                    <div style="height: 2px; width: 100%; background: linear-gradient(to right, transparent, rgba(255, 255, 255, 0.3), transparent); box-shadow: 0 0 10px rgba(255, 255, 255, 0.1); margin-bottom: 20px;"></div>
                                """, unsafe_allow_html=True)
    
                                st.metric("Format Score",
                                          f"{int(analysis.get('format_score', 0))}%")
                                st.metric("Section Score",
                                          f"{int(analysis.get('section_score', 0))}%")
    
                                st.markdown("</div>", unsafe_allow_html=True)

                            with st.container(key="inner_card_suggestions"):
                                # Suggestions Card with improved UI
                                st.markdown("""
                                <div style="margin-bottom: 2rem;">
                                    <h2 style="margin-bottom: 10px; padding-bottom: 0;"><i class='fas fa-clipboard-list' style='color: var(--primary); font-size: 1.2rem; margin-right: 0.5rem;'></i> Optimization Suggestions</h2>
                                    <div style="height: 2px; width: 100%; background: linear-gradient(to right, transparent, rgba(255, 255, 255, 0.3), transparent); box-shadow: 0 0 10px rgba(255, 255, 255, 0.1); margin-bottom: 20px;"></div>
                                """, unsafe_allow_html=True)
    
                                    # Contact Section
                                if analysis.get('contact_suggestions'):
                                        st.markdown("""
                                        <h3 style='color: var(--text-primary); margin-top: 20px; margin-bottom: 5px; font-size: 1.2rem;'><i class='fas fa-phone-alt' style='color: var(--primary); margin-right: 0.5rem;'></i> Contact Information</h3>
                                        <div style="height: 1px; width: 100%; background: linear-gradient(to right, transparent, rgba(255, 255, 255, 0.3), transparent); box-shadow: 0 0 5px rgba(255, 255, 255, 0.1); margin-bottom: 15px;"></div>
                                        """, unsafe_allow_html=True)
                                        for suggestion in analysis.get('contact_suggestions', []):
                                            st.markdown(f"- ✓ {suggestion}")
    
                                    # Summary Section
                                if analysis.get('summary_suggestions'):
                                        st.markdown("""
                                        <h3 style='color: var(--text-primary); margin-top: 20px; margin-bottom: 5px; font-size: 1.2rem;'><i class='fas fa-file-alt' style='color: var(--primary); margin-right: 0.5rem;'></i> Professional Summary</h3>
                                        <div style="height: 1px; width: 100%; background: linear-gradient(to right, transparent, rgba(255, 255, 255, 0.3), transparent); box-shadow: 0 0 5px rgba(255, 255, 255, 0.1); margin-bottom: 15px;"></div>
                                        """, unsafe_allow_html=True)
                                        for suggestion in analysis.get('summary_suggestions', []):
                                            st.markdown(f"- ✓ {suggestion}")
    
                                    # Skills Section
                                if analysis.get('skills_suggestions') or analysis['keyword_match']['missing_skills']:
                                        st.markdown("""
                                        <h3 style='color: var(--text-primary); margin-top: 20px; margin-bottom: 5px; font-size: 1.2rem;'><i class='fas fa-bullseye' style='color: var(--primary); margin-right: 0.5rem;'></i> Skills</h3>
                                        <div style="height: 1px; width: 100%; background: linear-gradient(to right, transparent, rgba(255, 255, 255, 0.3), transparent); box-shadow: 0 0 5px rgba(255, 255, 255, 0.1); margin-bottom: 15px;"></div>
                                        """, unsafe_allow_html=True)
                                        for suggestion in analysis.get('skills_suggestions', []):
                                            st.markdown(f"- ✓ {suggestion}")
                                        if analysis['keyword_match']['missing_skills']:
                                            st.markdown("- ✓ Consider adding these relevant skills:")
                                            for skill in analysis['keyword_match']['missing_skills']:
                                                st.markdown(f"  - {skill}")
    
                                    # Experience Section
                                if analysis.get('experience_suggestions'):
                                        st.markdown("""
                                        <h3 style='color: var(--text-primary); margin-top: 20px; margin-bottom: 5px; font-size: 1.2rem;'><i class='fas fa-briefcase' style='color: var(--primary); margin-right: 0.5rem;'></i> Work Experience</h3>
                                        <div style="height: 1px; width: 100%; background: linear-gradient(to right, transparent, rgba(255, 255, 255, 0.3), transparent); box-shadow: 0 0 5px rgba(255, 255, 255, 0.1); margin-bottom: 15px;"></div>
                                        """, unsafe_allow_html=True)
                                        for suggestion in analysis.get('experience_suggestions', []):
                                            st.markdown(f"- ✓ {suggestion}")
    
                                    # Education Section
                                if analysis.get('education_suggestions'):
                                        st.markdown("""
                                        <h3 style='color: var(--text-primary); margin-top: 20px; margin-bottom: 5px; font-size: 1.2rem;'><i class='fas fa-graduation-cap' style='color: var(--primary); margin-right: 0.5rem;'></i> Education</h3>
                                        <div style="height: 1px; width: 100%; background: linear-gradient(to right, transparent, rgba(255, 255, 255, 0.3), transparent); box-shadow: 0 0 5px rgba(255, 255, 255, 0.1); margin-bottom: 15px;"></div>
                                        """, unsafe_allow_html=True)
                                        for suggestion in analysis.get('education_suggestions', []):
                                            st.markdown(f"- ✓ {suggestion}")
    
                                    # General Formatting Suggestions
                                if analysis.get('format_suggestions'):
                                        st.markdown("""
                                        <h3 style='color: var(--text-primary); margin-top: 20px; margin-bottom: 5px; font-size: 1.2rem;'><i class='fas fa-file-code' style='color: var(--primary); margin-right: 0.5rem;'></i> Formatting</h3>
                                        <div style="height: 1px; width: 100%; background: linear-gradient(to right, transparent, rgba(255, 255, 255, 0.3), transparent); box-shadow: 0 0 5px rgba(255, 255, 255, 0.1); margin-bottom: 15px;"></div>
                                        """, unsafe_allow_html=True)
                                        for suggestion in analysis.get('format_suggestions', []):
                                            st.markdown(f"- ✓ {suggestion}")
    
                                st.markdown("</div>", unsafe_allow_html=True)


                    with st.container(key="videos_wrapper"):
                        st.markdown("<h2 style='margin-top: 0; margin-bottom: 30px;'><i class='fas fa-tv' style='color: var(--primary); font-size: 1.5rem; margin-right: 0.5rem;'></i> Helpful Video Recommendations on Resume Writing</h2>", unsafe_allow_html=True)

                        for category, videos in RESUME_VIDEOS.items():
                            cols = st.columns(2)
                            for i, video in enumerate(videos):
                                with cols[i % 2]:
                                    video_id = video[1].split('/')[-1]
                                    st.markdown(f"""
                                    <div class="glass-card" style="padding: 1rem; margin-bottom: 1rem; border-radius: 12px; transition: transform 0.3s ease;">
                                        <div style="position: relative; padding-bottom: 56.25%; height: 0; overflow: hidden; border-radius: 8px; margin-bottom: 12px; box-shadow: 0 4px 15px rgba(0,0,0,0.2);">
                                            <iframe src="https://www.youtube.com/embed/{video_id}" style="position: absolute; top: 0; left: 0; width: 100%; height: 100%; border: 0;" allowfullscreen></iframe>
                                        </div>
                                        <h4 style="color: var(--text-primary); font-size: 1rem; margin: 0; font-weight: 500; display: -webkit-box; -webkit-line-clamp: 2; -webkit-box-orient: vertical; overflow: hidden;">
                                            <i class="fab fa-youtube" style="color: #ff0000; margin-right: 8px; font-size: 1.1rem;"></i>{video[0]}
                                        </h4>
                                    </div>
                                    """, unsafe_allow_html=True)

        with analyzer_tabs[1]:
            hero_section(
                "AI-Powered Resume Analysis",
                "Get detailed insights from advanced AI models that analyze your resume and provide personalized recommendations."
            )

            # AI Model Selection (Hidden, defaulted to Gemini)
            ai_model = "Google Gemini"
             
            # Job Role Selection for AI Analysis
            categories = list(self.job_roles.keys())
            
            col1, col2 = st.columns(2)
            with col1:
                selected_category = st.selectbox("Target Industry", categories, key="ai_category")

            with col2:
                roles = list(self.job_roles[selected_category].keys())
                selected_role = st.selectbox("Target Role", roles, key="ai_role")

            # Add job description input option
            use_custom_job_desc = st.checkbox("Use custom job description", value=False, 
                                             help="Enable this to provide a specific job description for more targeted analysis")
            
            custom_job_description = ""
            if use_custom_job_desc:
                custom_job_description = st.text_area(
                    "Paste the job description here",
                    height=200,
                    placeholder="Paste the full job description from the company here for more targeted analysis...",
                    help="Providing the actual job description will help the AI analyze your resume specifically for this position"
                )
                
                st.markdown("""
                <div style='background: rgba(46, 134, 222, 0.1); border-left: 4px solid var(--primary); padding: 15px; border-radius: 10px; margin: 10px 0; color: var(--text-primary);'>
                    <p style='margin: 0;'><i class="fas fa-lightbulb" style="color: var(--primary);"></i> <strong>Pro Tip:</strong> Including the actual job description significantly improves the accuracy of the analysis and provides more relevant recommendations tailored to the specific position.</p>
                </div>
                """, unsafe_allow_html=True)

            role_info = self.job_roles[selected_category][selected_role]

            # Display role information
            st.markdown(f"""
            <div style='display: grid; grid-template-columns: 1fr 1fr; gap: 20px; margin: 10px 0;'>
                <div class='glass-card' style='margin: 0; height: 100%; border-radius: 24px;'>
                    <h3 style='color: var(--primary); margin-bottom: 0.5rem; margin-top: 0;'>{selected_role}</h3>
                    <p style='margin-bottom: 0;'>{role_info['description']}</p>
                </div>
                <div class='glass-card' style='margin: 0; height: 100%; border-radius: 24px;'>
                    <h4 style='color: var(--text-primary); margin-bottom: 0.5rem; margin-top: 0;'>Required Skills:</h4>
                    <p style='color: var(--text-secondary); margin-bottom: 0;'>{', '.join(role_info['required_skills'])}</p>
                </div>
            </div>
            """, unsafe_allow_html=True)

            # File Upload for AI Analysis
            uploaded_file = st.file_uploader(
    "Upload your resume", type=[
        'pdf', 'docx'], key="ai_file")

            if not uploaded_file:
            # Display empty state with a prominent upload button
                st.markdown(
                self.render_empty_state(
            "fas fa-robot",
                        "Upload your resume to get AI-powered analysis and recommendations"
        ),
        unsafe_allow_html=True
    )
            else:
                # Add a prominent analyze button
                analyze_ai = st.button("🤖 Analyze with AI",
                                type="primary",
                                use_container_width=True,
                                key="analyze_ai_button")

                if analyze_ai:
                    if True:
                        # Get file content
                        text = ""
                        try:
                            if uploaded_file.type == "application/pdf":
                                text = self.analyzer.extract_text_from_pdf(
                                    uploaded_file)
                            elif uploaded_file.type == "application/vnd.openxmlformats-officedocument.wordprocessingml.document":
                                text = self.analyzer.extract_text_from_docx(
                                    uploaded_file)
                            else:
                                text = uploaded_file.getvalue().decode()
                        except Exception as e:
                            st.error(f"Error reading file: {str(e)}")
                            st.stop()

                        # Analyze with AI
                        try:
                            # Show a loading animation
                            with st.spinner("🤖 AI is analyzing your resume..."):
                                progress_bar = st.progress(0)
                                
                                # Get the selected model
                                selected_model = "Google Gemini"
                                
                                # Update progress
                                progress_bar.progress(10)
                                
                                # Extract text from the resume
                                analyzer = AIResumeAnalyzer()
                                if uploaded_file.type == "application/pdf":
                                    resume_text = analyzer.extract_text_from_pdf(
                                        uploaded_file)
                                elif uploaded_file.type == "application/vnd.openxmlformats-officedocument.wordprocessingml.document":
                                    resume_text = analyzer.extract_text_from_docx(
                                        uploaded_file)
                                else:
                                    # For text files or other formats
                                    resume_text = uploaded_file.getvalue().decode('utf-8')
                                
                                # Initialize the AI analyzer (moved after text extraction)
                                progress_bar.progress(30)
                                
                                # Get the job role
                                job_role = selected_role if selected_role else "Not specified"
                                
                                # Update progress
                                progress_bar.progress(50)
                                
                                # Analyze the resume with Google Gemini
                                if use_custom_job_desc and custom_job_description:
                                    # Use custom job description for analysis
                                    analysis_result = analyzer.analyze_resume_with_gemini(
                                        resume_text, job_role=job_role, job_description=custom_job_description)
                                    # Show that custom job description was used
                                    st.session_state['used_custom_job_desc'] = True
                                else:
                                    # Use standard role-based analysis
                                    analysis_result = analyzer.analyze_resume_with_gemini(
                                        resume_text, job_role=job_role)
                                    st.session_state['used_custom_job_desc'] = False

                                
                                # Update progress
                                progress_bar.progress(80)
                                
                                # Save the analysis to the database
                                if analysis_result and "error" not in analysis_result:
                                    # Extract the resume score
                                    resume_score = analysis_result.get(
                                        "resume_score", 0)
                                    
                                    # Save to database
                                    save_ai_analysis_data(
                                        None,  # No user_id needed
                                        {
                                            "model_used": selected_model,
                                            "resume_score": resume_score,
                                            "job_role": job_role
                                        }
                                    )

                                # Complete the progress
                                progress_bar.progress(100)
                                
                                # Display the analysis result
                                if analysis_result and "error" not in analysis_result:
                                    st.markdown("""
                                    <div style="background: rgba(46, 134, 222, 0.1); border: 1px solid rgba(46, 134, 222, 0.2); border-radius: 8px; padding: 12px 16px; margin: 10px 0; display: flex; align-items: center;">
                                        <i class="fas fa-check-circle" style="color: #2ecc71; margin-right: 10px; font-size: 1.1rem;"></i>
                                        <span style="color: var(--text-primary);">Analysis complete!</span>
                                    </div>
                                    """, unsafe_allow_html=True)
                                    
                                    # Extract data from the analysis
                                    full_response = analysis_result.get(
                                        "analysis", "")
                                    resume_score = analysis_result.get(
                                        "resume_score", 0)
                                    ats_score = analysis_result.get(
                                        "ats_score", 0)
                                    model_used = analysis_result.get(
                                        "model_used", selected_model)
                                    
                                    # Store the full response in session state for download
                                    st.session_state['full_analysis'] = full_response
                                    
                                    
                                    # Get current date
                                    from datetime import datetime
                                    current_date = datetime.now().strftime("%B %d, %Y")
                                    
                                    with st.container(key="ai_report_wrapper"):
                                        # Create a modern styled header for the report
                                        st.markdown(f"""
                                        <div class="glass-card" style="padding: 20px; border-radius: 10px; margin-bottom: 20px;">
                                            <h2 style="margin-bottom: 10px;">AI Resume Analysis Report</h2>
                                            <div style="display: flex; flex-wrap: wrap; gap: 20px;">
                                                <div style="flex: 1; min-width: 200px;">
                                                    <p><strong>Job Role:</strong> {job_role if job_role else "Not specified"}</p>
                                                    <p><strong>Analysis Date:</strong> {current_date}</p>                                                                                                                                        </div>
                                                <div style="flex: 1; min-width: 200px;">
                                                    <p><strong>AI Model:</strong> {model_used}</p>
                                                    <p><strong>Overall Score:</strong> {resume_score}/100 - {"Excellent" if resume_score >= 80 else "Good" if resume_score >= 60 else "Needs Improvement"}</p>
                                                    {f'<p style="color: #4CAF50;"><strong>✓ Custom Job Description Used</strong></p>' if st.session_state.get('used_custom_job_desc', False) else ''}
                                        </div>
                                        """, unsafe_allow_html=True)

                                        # Add gauge charts for scores
                                        import plotly.graph_objects as go

                                        # Center the single Resume Score gauge
                                        _, gauge_col, _ = st.columns([1, 2, 1])

                                        with gauge_col:
                                            # Resume Score Gauge
                                            fig1 = go.Figure(go.Indicator(
                                                mode="gauge+number",
                                                value=resume_score,
                                                domain={'x': [0, 1], 'y': [0, 1]},
                                                title={'text': "Resume Score", 'font': {'size': 16}},
                                                gauge={
                                                    'axis': {'range': [0, 100], 'tickwidth': 1, 'tickcolor': "rgba(148,163,184,0.3)"},
                                                    'bar': {'color': "#2E86DE"},
                                                    'bgcolor': "rgba(148,163,184,0.15)",
                                                    'borderwidth': 0,
                                                    'threshold': {
                                                        'line': {'color': "#60A5FA", 'width': 4},
                                                        'thickness': 0.75,
                                                        'value': resume_score
                                                    }
                                                }
                                            ))

                                            fig1.update_layout(
                                                height=250,
                                                margin=dict(l=20, r=20, t=50, b=20),
                                            )

                                            st.plotly_chart(fig1, use_container_width=True)

                                            status = "Excellent" if resume_score >= 80 else "Good" if resume_score >= 60 else "Needs Improvement"
                                            st.markdown(f"<div style='text-align: center; font-weight: bold;'>{status}</div>", unsafe_allow_html=True)

                                        # Add Job Description Match Score if custom job description was used
                                        if st.session_state.get('used_custom_job_desc', False) and custom_job_description:
                                            # Extract job match score from analysis result or calculate it
                                            job_match_score = analysis_result.get("job_match_score", 0)
                                            if not job_match_score and "job_match" in analysis_result:
                                                job_match_score = analysis_result["job_match"].get("score", 0)

                                            # If we have a job match score, display it
                                            if job_match_score:
                                                st.markdown("""
                                                <h3 style="background: linear-gradient(90deg, #4d7c0f, #84cc16); color: white; padding: 10px; border-radius: 5px; margin-top: 20px;">
                                                    <i class="fas fa-handshake"></i> Job Description Match Analysis
                                                </h3>
                                                """, unsafe_allow_html=True)

                                                col1, col2 = st.columns(2)

                                                with col1:
                                                    # Job Match Score Gauge
                                                    fig3 = go.Figure(go.Indicator(
                                                        mode="gauge+number",
                                                        value=job_match_score,
                                                        domain={'x': [0, 1], 'y': [0, 1]},
                                                        title={'text': "Job Match Score", 'font': {'size': 16}},
                                                        gauge={
                                                            'axis': {'range': [0, 100], 'tickwidth': 1},
                                                            'bar': {'color': "#4CAF50" if job_match_score >= 80 else "#FFA500" if job_match_score >= 60 else "#FF4444"},
                                                            'bgcolor': "white",
                                                            'borderwidth': 2,
                                                            'bordercolor': "gray",
                                                            'steps': [
                                                                {'range': [0, 40], 'color': 'rgba(255, 68, 68, 0.2)'},
                                                                {'range': [40, 60], 'color': 'rgba(255, 165, 0, 0.2)'},
                                                                {'range': [60, 80], 'color': 'rgba(255, 214, 0, 0.2)'},
                                                                {'range': [80, 100], 'color': 'rgba(76, 175, 80, 0.2)'}
                                                            ],
                                                            'threshold': {
                                                                'line': {'color': "red", 'width': 4},
                                                                'thickness': 0.75,
                                                                'value': 60
                                                            }
                                                        }
                                                    ))

                                                    fig3.update_layout(
                                                        height=250,
                                                        margin=dict(l=20, r=20, t=50, b=20),
                                                    )

                                                    st.plotly_chart(fig3, use_container_width=True)

                                                    match_status = "Excellent Match" if job_match_score >= 80 else "Good Match" if job_match_score >= 60 else "Low Match"
                                                    st.markdown(f"<div style='text-align: center; font-weight: bold;'>{match_status}</div>", unsafe_allow_html=True)

                                                with col2:
                                                    st.markdown("""
                                                    <div style="background-color: #262730; padding: 20px; border-radius: 10px; height: 100%;">
                                                        <h4 style="color: #ffffff; margin-bottom: 15px;">What This Means</h4>
                                                        <p style="color: #ffffff;">This score represents how well your resume matches the specific job description you provided.</p>
                                                        <ul style="color: #ffffff; padding-left: 20px;">
                                                            <li><strong>80-100:</strong> Excellent match - your resume is highly aligned with this job</li>
                                                            <li><strong>60-79:</strong> Good match - your resume matches many requirements</li>
                                                            <li><strong>Below 60:</strong> Consider tailoring your resume more specifically to this job</li>
                                                        </ul>
                                                    </div>
                                                    """, unsafe_allow_html=True)


                                        # Format the full response with better styling
                                        formatted_analysis = full_response

                                        # Replace section headers with styled headers
                                        def _get_ai_style(title, icon_class):
                                            return f'''<div class="ai-report-inner-card">
                                                <h2 style="margin-bottom: 15px; padding-bottom: 0; text-align: center; font-style: italic; display: flex; justify-content: center; align-items: center;"><i class="{icon_class}" style="color: var(--primary); margin-right: 12px;"></i>{title}</h2>
                                                <div style="height: 1px; width: 100%; background: linear-gradient(to right, transparent, rgba(255, 255, 255, 0.1), transparent); margin-bottom: 25px;"></div>
                                                <div class="section-content" style="font-style: italic; line-height: 1.6;">'''

                                        section_styles = {
                                            "## Overall Analysis": _get_ai_style("Overall Analysis", "fas fa-chart-line"),
                                            "## Overall Assessment": _get_ai_style("Overall Assessment", "fas fa-chart-line"),
                                            "## Profile Analysis": _get_ai_style("Profile Analysis", "fas fa-user-tie"),
                                            "## Professional Profile Analysis": _get_ai_style("Professional Profile Analysis", "fas fa-user-tie"),
                                            "## Skills Analysis": _get_ai_style("Skills Analysis", "fas fa-tools"),
                                            "## Experience Analysis": _get_ai_style("Experience Analysis", "fas fa-briefcase"),
                                            "## Education Analysis": _get_ai_style("Education Analysis", "fas fa-graduation-cap"),
                                            "## Strength Highlights": _get_ai_style("Strength Highlights", "fas fa-check-circle"),
                                            "## Key Strengths": _get_ai_style("Key Strengths", "fas fa-check-circle"),
                                            "## Areas to Improve": _get_ai_style("Areas to Improve", "fas fa-exclamation-circle"),
                                            "## Areas for Improvement": _get_ai_style("Areas for Improvement", "fas fa-exclamation-circle"),
                                            "## ATS Compatibility Analysis": _get_ai_style("ATS Compatibility Analysis", "fas fa-robot"),
                                            "## ATS Optimization Assessment": _get_ai_style("ATS Optimization Assessment", "fas fa-robot"),
                                            "## Role Alignment Analysis": _get_ai_style("Role Alignment Analysis", "fas fa-bullseye"),
                                            "## Job Match Analysis": _get_ai_style("Job Match Analysis", "fas fa-handshake"),
                                        }

                                        # Remove any introductory text before the first section
                                        first_section_idx = len(formatted_analysis)
                                        for section in section_styles.keys():
                                            idx = formatted_analysis.find(section)
                                            if idx != -1 and idx < first_section_idx:
                                                first_section_idx = idx
                                                
                                        if first_section_idx < len(formatted_analysis):
                                            formatted_analysis = formatted_analysis[first_section_idx:].strip()

                                        # Filter out unwanted sections from the display text
                                        unwanted_sections = ["## Recommended Courses", "## Resume Score"]
                                        for unwanted in unwanted_sections:
                                            if unwanted in formatted_analysis:
                                                start_pos = formatted_analysis.find(unwanted)
                                                # Find the start of the next section
                                                next_pos = -1
                                                for sec_key in section_styles.keys():
                                                    pos = formatted_analysis.find(sec_key, start_pos + len(unwanted))
                                                    if pos != -1 and (next_pos == -1 or pos < next_pos):
                                                        next_pos = pos
                                                
                                                if next_pos != -1:
                                                    formatted_analysis = formatted_analysis[:start_pos] + formatted_analysis[next_pos:]
                                                else:
                                                    formatted_analysis = formatted_analysis[:start_pos]
                                        
                                        # Also remove "ATS Score: XX/100" line from the text if it exists
                                        formatted_analysis = re.sub(r'ATS Score: \*\*?\d{1,3}/\d{1,3}\*\*?\n?', '', formatted_analysis)
                                        
                                        formatted_analysis = formatted_analysis.strip()

                                        # Apply the styling to each section
                                        for section, style in section_styles.items():
                                            if section in formatted_analysis:
                                                formatted_analysis = formatted_analysis.replace(
                                                    section, style)
                                                # Add closing div tags
                                                next_section = False
                                                for next_sec in section_styles.keys():
                                                    if next_sec != section and next_sec in formatted_analysis.split(style)[1]:
                                                        split_text = formatted_analysis.split(style)[1].split(next_sec)
                                                        formatted_analysis = formatted_analysis.split(style)[0] + style + split_text[0] + "</div></div>" + next_sec + "".join(split_text[1:])
                                                        next_section = True
                                                        break
                                                if not next_section:
                                                    formatted_analysis = formatted_analysis + "</div></div>"

                                        # Remove any extra closing div tags that might have been added
                                        formatted_analysis = formatted_analysis.replace("</div></div></div></div>", "</div></div>")

                                        # Ensure we don't have any orphaned closing tags at the end
                                        if formatted_analysis.endswith("</div>"):
                                            # Count opening and closing div tags
                                            open_tags = formatted_analysis.count("<div")
                                            close_tags = formatted_analysis.count("</div>")

                                            # If we have more closing than opening tags, remove the extras
                                            if close_tags > open_tags:
                                                excess = close_tags - open_tags
                                                formatted_analysis = formatted_analysis[:-6 * excess]

                                        # Clean up any visible HTML tags that might appear in the text
                                        formatted_analysis = formatted_analysis.replace("&lt;/div&gt;", "")
                                        formatted_analysis = formatted_analysis.replace("&lt;div&gt;", "")
                                        formatted_analysis = formatted_analysis.replace("<div>", "<div>")  # Ensure proper opening
                                        formatted_analysis = formatted_analysis.replace("</div>", "</div>")  # Ensure proper closing

                                        # Format subheadings with consistent spacing and symbols
                                        formatted_analysis = re.sub(
                                            r'(?:\n|<br>|\s)*(?:\*\*|\*|- )*[◈❖]\s*(.*?)\s*[◈❖](?:\*\*|\*|- |:)*(?:\n|<br>|\s)*',
                                            r'\n\n<div class="ai-subheading">- \1:</div>\n\n',
                                            formatted_analysis
                                        )

                                        # Add CSS for the report
                                        st.markdown("""
                                        <style>
                                            .ai-report-inner-card {
                                                border: 1px solid rgba(148,163,184,0.14);
                                                border-radius: 18px;
                                                background: transparent;
                                                box-shadow: 0 0 12px rgba(148,163,184,0.04);
                                                padding: 20px;
                                                margin-bottom: 2rem;
                                            }
                                            .section-content {
                                                color: var(--text-secondary);
                                            }
                                            .ai-report-inner-card h2 {
                                                color: var(--text-primary);
                                                margin-top: 0;
                                            }
                                            .ai-report-inner-card ul {
                                                padding-left: 20px;
                                            }
                                            .ai-report-inner-card p {
                                                margin-bottom: 10px;
                                            }
                                            .ai-report-inner-card li {
                                                margin-bottom: 5px;
                                            }
                                            .ai-subheading {
                                                margin-top: 24px !important;
                                                margin-bottom: 12px !important;
                                                font-weight: 600;
                                                color: var(--text-primary);
                                                font-size: 1.05em;
                                            }
                                            .ai-report-inner-card p:empty {
                                                display: none;
                                            }
                                        </style>
                                        """, unsafe_allow_html=True)

                                        # Display the formatted analysis
                                        st.markdown(f"""
                                        <div style="color: var(--text-primary);">
                                            {formatted_analysis}
                                        </div>
                                        """, unsafe_allow_html=True)


                                else:
                                    st.error(f"Analysis failed: {analysis_result.get('error', 'Unknown error')}")
                        except Exception as ai_error:
                            st.error(f"Error during AI analysis: {str(ai_error)}")
                            import traceback as tb
                            st.code(tb.format_exc())




    def render_home(self):
        apply_modern_styles()
        
        # Inject Home-specific CSS to fit content to screen and remove scroll
        st.markdown("""
            <style>
                /* Hide main scrollbar */
                ::-webkit-scrollbar {
                    display: none !important;
                }
                section.main {
                    overflow-y: hidden !important;
                }
                
                /* Aggressively hide scrollbars */
                [data-testid="stAppViewContainer"] {
                    overflow-y: hidden !important;
                    overflow-x: hidden !important;
                }
                html, body {
                    overflow: hidden !important;
                }
                
                /* Consistent spacing (1.5rem) but slightly larger content */
                .glass-card {
                    padding: 1.5rem !important; /* Keep consistent padding */
                    margin-bottom: 1.5rem !important; /* Keep consistent margin */
                }
                .glass-card h1 {
                    font-size: 2.3rem !important; /* Slightly bigger (was 2rem) */
                    margin-bottom: 0.5rem !important;
                }
                .glass-card h3 {
                    font-size: 1.25rem !important; /* Slightly bigger (was 1.1rem) */
                    margin-bottom: 1rem !important;
                }
                .glass-card p {
                    font-size: 1rem !important; /* Slightly bigger (was 0.9rem) */
                    margin-bottom: 0 !important;
                }
                
                /* Feature cards compacting */
                .feature-card {
                    padding: 1.5rem !important; /* Keep consistent padding */
                    margin-bottom: 1.5rem !important; /* Keep consistent margin */
                    height: 100% !important; 
                    min-height: auto !important; 
                    display: block !important; 
                }
                .feature-card i {
                    font-size: 2.2rem !important; /* Slightly bigger (was 2rem) */
                    margin-bottom: 1rem !important;
                }
                .feature-card h3 {
                    font-size: 1.15rem !important;
                    margin-bottom: 0px !important; /* Force zero margin */
                    padding-bottom: 0px !important;
                    line-height: 1.2 !important;
                }
                .feature-card p {
                    font-size: 0.95rem !important;
                    line-height: 1.4 !important;
                    margin-top: 2px !important; /* Minimal top margin */
                    padding-top: 0px !important;
                }
                
                /* Adjust block container padding to shift content UP */
                .block-container {
                    padding-top: 2rem !important;
                    padding-bottom: 0.5rem !important;
                    max-width: 95% !important;
                    margin-top: -3rem !important; /* Force shift UP */
                }
            </style>
        """, unsafe_allow_html=True)
        
        # Hero Section
        hero_section(
            "Lexicon : Smart AI Resume Analyzer",
            "Transform your career with AI-powered resume analysis and building. Get personalized insights and create professional resumes that stand out."
        )
        
        # Features Section
        col1, col2, col3 = st.columns(3)
        
        with col1:
            feature_card(
                "fas fa-robot",
                "AI-Powered Analysis",
                "Get instant feedback on your resume with advanced AI analysis."
            )
        
        with col2:
            feature_card(
                "fas fa-magic",
                "Smart Resume Builder",
                "Create professional resumes with our intelligent builder."
            )
            
        with col3:
            feature_card(
                "fas fa-chart-line",
                "Career Insights",
                "Access detailed analytics and personalized recommendations."
            )
        


        # Call-to-Action with Streamlit navigation
        col1, col2, col3 = st.columns([1, 1, 1])
        with col2:
            # Use a container with a key to create a unique class selector
            with st.container(key="get_started_container"):
                if st.button("Get Started Now", key="get_started_btn_rounded_v2", 
                            help="Click to start analyzing your resume",
                            use_container_width=True):
                    st.session_state.page = "resume_analyzer"
                    st.rerun()













    def main(self):
        """Main application entry point"""
        self.apply_global_styles()
        
        # Admin login/logout in sidebar
        with st.sidebar:
            # Add spacer to compensate for hidden header
            st.markdown('<div style="height: 3.5rem;"></div>', unsafe_allow_html=True)
            
            # Display Custom Logo
            try:
                st.image("logo_colored.png", use_container_width=True)
                st.markdown("<br>", unsafe_allow_html=True)
            except Exception as e:
                st.error(f"Error loading logo: {e}")
            
            # Determine default index based on current page
            current_page_clean = st.session_state.get('page', 'home')
            options = list(self.pages.keys())
            try:
                # Create a mapping to find the index
                cleaned_options = [opt.lower().replace(" ", "_") for opt in options]
                default_index = cleaned_options.index(current_page_clean)
            except ValueError:
                default_index = 0
            
            # Navigation Buttons
            # Separator Line
            st.markdown("""
                <div style="
                    height: 2px;
                    width: 100%;
                    background: linear-gradient(90deg, rgba(255,255,255,0) 0%, rgba(46, 134, 222, 0.5) 50%, rgba(255,255,255,0) 100%);
                    margin: 20px 0;
                    box-shadow: 0 2px 4px rgba(0,0,0,0.3);
                "></div>
            """, unsafe_allow_html=True)

            for page_name in options:
                if page_name == "Home":
                    icon_name = ":material/home:"
                elif page_name == "Resume Analyzer":
                    icon_name = ":material/smart_toy:"
                elif page_name == "Resume Builder":
                    icon_name = ":material/auto_fix_high:"
                elif page_name == "Job Search":
                    icon_name = ":material/work:"
                else:
                    icon_name = ":material/description:"
                
                if st.button(f"{page_name}", icon=icon_name, key=f"nav_{page_name}", use_container_width=True):
                    cleaned_name = page_name.lower().replace(" ", "_")
                    st.session_state.page = cleaned_name
                    st.rerun()




        


        # Force home page on first load
        if 'initial_load' not in st.session_state:
            st.session_state.initial_load = True
            st.session_state.page = 'home'
            st.rerun()
        
        # Get current page and render it
        current_page = st.session_state.get('page', 'home')
        
        # Create a mapping of cleaned page names to original names
        page_mapping = {name.lower().replace(" ", "_"): name 
                       for name in self.pages.keys()}
        
        # Render the appropriate page
        if current_page in page_mapping:
            self.pages[page_mapping[current_page]]()
        else:
            # Default to home page if invalid page
            self.render_home()
    
        # Add footer to every page


if __name__ == "__main__":
    app = ResumeApp()
    app.main()