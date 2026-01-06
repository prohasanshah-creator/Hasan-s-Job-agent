import streamlit as st
import pandas as pd
from jobspy import scrape_jobs
from typing import List, Optional

# Page Configuration
st.set_page_config(
    page_title="Hasan's Job Finder",
    page_icon="🎯",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Initialize Session State
if 'all_jobs' not in st.session_state:
    st.session_state['all_jobs'] = pd.DataFrame()

if 'offset' not in st.session_state:
    st.session_state['offset'] = 0

# Custom CSS
st.markdown("""
<style>
    /* Remove default Streamlit header */
    header[data-testid="stHeader"] {
        background-color: transparent;
    }
    
    .stApp {
        background: linear-gradient(135deg, #1e3a8a 0%, #7e22ce 100%);
    }
    
    .main-header {
        font-size: 3rem;
        font-weight: 900;
        color: white;
        text-align: center;
        margin-bottom: 0.5rem;
        text-shadow: 2px 2px 8px rgba(0,0,0,0.4);
    }
    
    .sub-header {
        font-size: 1.5rem;
        color: #888888;
        text-align: center;
        margin-bottom: 2rem;
        font-style: italic;
    }
    
    .logo-container {
        text-align: center;
        margin-bottom: 1rem;
    }
    
    .metric-card {
        background: white;
        padding: 1.5rem;
        border-radius: 12px;
        box-shadow: 0 4px 6px rgba(0,0,0,0.1);
        margin-bottom: 1rem;
    }
</style>
""", unsafe_allow_html=True)


def map_date_to_hours(date_option: str) -> Optional[int]:
    """Map user-friendly date options to hours for jobspy."""
    mapping = {
        "Past 24 Hours": 24,
        "Past 3 Days": 72,
        "Past Week": 168,
        "Anytime": None
    }
    return mapping.get(date_option, None)


def determine_location(work_styles: List[str], user_location: str) -> str:
    """Determine location based on work style selection."""
    if work_styles == ["Remote"]:
        return "Remote"
    else:
        return user_location


def perform_search(
    job_title: str,
    location: str,
    job_boards: List[str],
    job_type: str,
    hours_old: Optional[int],
    job_count: int,
    offset_val: int
) -> pd.DataFrame:
    """
    Perform a job search with the given parameters and offset.
    Returns a dataframe of jobs or empty dataframe on error.
    """
    try:
        # Build scraper parameters
        scrape_params = {
            "site_name": job_boards,
            "search_term": job_title,
            "location": location,
            "results_wanted": job_count,
            "country_indeed": "USA",
            "offset": offset_val
        }
        
        # Add job type
        if job_type:
            scrape_params["job_type"] = job_type
        
        # Add hours_old only if not None
        if hours_old is not None:
            scrape_params["hours_old"] = hours_old
        
        # Scrape jobs
        with st.spinner(f"🔍 Searching {len(job_boards)} boards (offset: {offset_val})..."):
            jobs_df = scrape_jobs(**scrape_params)
        
        if jobs_df is None or len(jobs_df) == 0:
            return pd.DataFrame()
        
        # Ensure required columns exist
        required_columns = ['title', 'company', 'job_url', 'location', 'date_posted']
        for col in required_columns:
            if col not in jobs_df.columns:
                jobs_df[col] = "N/A"
            else:
                jobs_df[col] = jobs_df[col].fillna("N/A")
        
        return jobs_df
        
    except Exception as e:
        st.error(f"❌ Search failed: {str(e)}")
        return pd.DataFrame()


def main():
    # Header with Logo
    import os
    
    # Check if logo.png exists
    logo_path = "logo.png"
    if os.path.exists(logo_path):
        st.markdown('<div class="logo-container">', unsafe_allow_html=True)
        st.image(logo_path, width=120)
        st.markdown('</div>', unsafe_allow_html=True)
    
    # Main Header
    st.markdown('<h1 class="main-header">Hasan\'s Job Finder</h1>', unsafe_allow_html=True)
    
    # Sub-headline
    st.markdown('<h3 class="sub-header">masla jeda v ho masla e koi nhi</h3>', unsafe_allow_html=True)
    
    # Sidebar Controls
    with st.sidebar:
        st.title("Monthly fees jazzcash krogy ya cash udhaar kar k sharminda na krna")
        
        st.markdown("---")
        
        # Job Title
        job_title = st.text_input(
            "💼 Job Title",
            placeholder="Title konsa Chahiye",
            help="Enter the job title you're looking for"
        )
        
        # Location
        location = st.text_input(
            "📍 Location",
            placeholder="New York, NY",
            help="City, State or 'Remote' for remote jobs"
        )
        
        st.markdown("---")
        
        # Job Boards
        job_boards = st.multiselect(
            "🌐 Job Boards",
            options=["linkedin", "indeed", "glassdoor", "zip_recruiter", "google"],
            default=["linkedin", "indeed", "glassdoor", "zip_recruiter", "google"],
            help="Select which job boards to search"
        )
        
        # Work Style
        work_styles = st.multiselect(
            "🏠 Work Style",
            options=["On-site", "Remote", "Hybrid"],
            default=["On-site", "Remote", "Hybrid"],
            help="Select preferred work arrangements"
        )
        
        # Job Type
        job_type = st.selectbox(
            "📋 Job Type",
            options=["fulltime", "contract", "parttime", "internship"],
            index=0,
            help="Select employment type"
        )
        
        st.markdown("---")
        
        # Date Posted
        date_posted = st.selectbox(
            "📅 Date Posted",
            options=["Past 24 Hours", "Past 3 Days", "Past Week", "Anytime"],
            index=2,
            help="Filter by posting date"
        )
        
        # Job Count per Batch
        job_count = st.number_input(
            "🔢 Job Count per Batch",
            min_value=5,
            max_value=100,
            value=30,
            step=5,
            help="Number of jobs to fetch per search/load"
        )
        
        st.markdown("---")
        
        # Button 1: Find Jobs (New Search)
        find_jobs = st.button("🚀 FIND JOBS", type="primary", use_container_width=True)
        
        # Button 2: Load More Jobs (only if we have jobs)
        if not st.session_state['all_jobs'].empty:
            st.markdown("---")
            load_more = st.button("➕ LOAD MORE JOBS", use_container_width=True)
        else:
            load_more = False
        
        # Show current offset if we have jobs
        if not st.session_state['all_jobs'].empty:
            st.markdown("---")
            st.info(f"📊 Current offset: {st.session_state['offset']}\n\n📈 Total in stack: {len(st.session_state['all_jobs'])}")
    
    # Main Content
    
    # Button 1: Find Jobs (New Search)
    if find_jobs:
        # Validation
        errors = []
        if not job_title:
            errors.append("⚠️ Please enter a job title")
        if not location:
            errors.append("⚠️ Please enter a location")
        if not job_boards:
            errors.append("⚠️ Please select at least one job board")
        if not work_styles:
            errors.append("⚠️ Please select at least one work style")
        
        if errors:
            for error in errors:
                st.error(error)
        else:
            # Reset offset to 0 (new search)
            st.session_state['offset'] = 0
            
            # Determine location
            scraper_location = determine_location(work_styles, location)
            hours_old = map_date_to_hours(date_posted)
            
            st.info(f"🔄 Starting new search for '{job_title}' in '{scraper_location}'...")
            
            # Perform search with offset 0
            new_jobs = perform_search(
                job_title=job_title,
                location=scraper_location,
                job_boards=job_boards,
                job_type=job_type,
                hours_old=hours_old,
                job_count=job_count,
                offset_val=0
            )
            
            if new_jobs.empty:
                st.warning("⚠️ No jobs found. Try different criteria.")
                st.session_state['all_jobs'] = pd.DataFrame()
            else:
                # Overwrite session state with new results
                st.session_state['all_jobs'] = new_jobs
                st.success(f"✅ Found {len(new_jobs)} jobs! Hit 'Load More' to stack more.")
                st.rerun()
    
    # Button 2: Load More Jobs (Append)
    elif load_more:
        # Validation
        if not job_title or not location or not job_boards:
            st.error("⚠️ Please fill in all search criteria first.")
        else:
            # Increment offset
            st.session_state['offset'] += job_count
            
            # Determine location
            scraper_location = determine_location(work_styles, location)
            hours_old = map_date_to_hours(date_posted)
            
            st.info(f"➕ Loading more jobs (offset: {st.session_state['offset']})...")
            
            # Perform search with current offset
            new_jobs = perform_search(
                job_title=job_title,
                location=scraper_location,
                job_boards=job_boards,
                job_type=job_type,
                hours_old=hours_old,
                job_count=job_count,
                offset_val=st.session_state['offset']
            )
            
            if new_jobs.empty:
                st.warning(f"⚠️ No more jobs found at offset {st.session_state['offset']}. You've reached the end!")
                # Decrement offset back since no new jobs
                st.session_state['offset'] -= job_count
            else:
                # Append to existing jobs
                combined = pd.concat([st.session_state['all_jobs'], new_jobs], ignore_index=True)
                
                # Drop duplicates based on job_url (or title+company as fallback)
                if 'job_url' in combined.columns:
                    before_dedup = len(combined)
                    combined = combined.drop_duplicates(subset=['job_url'], keep='first')
                    after_dedup = len(combined)
                    dupes_removed = before_dedup - after_dedup
                else:
                    combined = combined.drop_duplicates(subset=['title', 'company'], keep='first')
                    dupes_removed = 0
                
                # Update session state
                st.session_state['all_jobs'] = combined
                
                if dupes_removed > 0:
                    st.success(f"✅ Loaded {len(new_jobs)} more jobs! ({dupes_removed} duplicates removed)")
                else:
                    st.success(f"✅ Loaded {len(new_jobs)} more jobs!")
                
                st.rerun()
    
    # Display Results (if any)
    if not st.session_state['all_jobs'].empty:
        st.markdown("---")
        
        # Display Metric
        total_jobs = len(st.session_state['all_jobs'])
        st.markdown(f'<div class="metric-card"><h2>📊 Total Jobs Found: {total_jobs}</h2></div>', unsafe_allow_html=True)
        
        # Create display dataframe
        display_df = st.session_state['all_jobs'][['title', 'company', 'location', 'date_posted', 'job_url']].copy()
        display_df.columns = ['Title', 'Company', 'Location', 'Date Posted', 'Apply Link']
        
        # Display table
        st.markdown("### 📋 Your Job Stack")
        st.dataframe(
            display_df,
            use_container_width=True,
            height=500,
            column_config={
                "Apply Link": st.column_config.LinkColumn("Apply Link"),
                "Title": st.column_config.TextColumn("Title", width="large"),
                "Company": st.column_config.TextColumn("Company", width="medium"),
                "Location": st.column_config.TextColumn("Location", width="medium"),
                "Date Posted": st.column_config.TextColumn("Date Posted", width="small")
            }
        )
        
        # Download button
        st.markdown("---")
        csv = display_df.to_csv(index=False)
        st.download_button(
            label=f"📥 Download All {total_jobs} Jobs as CSV",
            data=csv,
            file_name="jobs_stack.csv",
            mime="text/csv",
            use_container_width=True
        )
    
    else:
        # Welcome screen
        st.markdown("""
        ### 👋 Welcome to Job Sniper V5 - Infinite Scroll Edition!
        
        The **ultimate job stacker** - never run out of opportunities!
        
        #### 🚀 How Infinite Scroll Works
        
        **Traditional Search:**
        ```
        Search → Get 30 jobs → Done
        Want more? → Start over → Lose previous results
        ```
        
        **V5 Infinite Scroll:**
        ```
        Search → Get 30 jobs → Stack them
        Load More → Get 30 MORE jobs → Stack them
        Load More → Get 30 MORE jobs → Stack them
        ...Keep stacking until you have 100s of jobs!
        ```
        
        #### 🎯 Key Features
        
        **Session State Memory:**
        - Jobs are stored in `st.session_state['all_jobs']`
        - Offset tracked in `st.session_state['offset']`
        - Results persist across button clicks
        
        **Two Modes:**
        1. **"FIND JOBS"** - Starts fresh (offset = 0)
        2. **"LOAD MORE JOBS"** - Appends more (offset += batch size)
        
        **Smart Deduplication:**
        - Removes duplicate jobs based on URL
        - Fallback to title+company if URL missing
        - Keeps first occurrence
        
        **Pure Stacking:**
        - No filters
        - No scoring
        - No hidden exclusions
        - Just keep adding to the pile!
        
        ---
        
        ### 📖 Usage Guide
        
        **Step 1: Initial Search**
        1. Fill in job title, location
        2. Select boards, work style, job type
        3. Set "Job Count per Batch" (default 30)
        4. Click **"🚀 FIND JOBS"**
        5. Get your first batch
        
        **Step 2: Stack More Jobs**
        1. Click **"➕ LOAD MORE JOBS"**
        2. App fetches next 30 (offset += 30)
        3. New jobs appended to stack
        4. Duplicates automatically removed
        5. Total count updates
        
        **Step 3: Repeat**
        - Keep clicking "Load More" until satisfied
        - Stack 50, 100, 200+ jobs
        - Download full stack as CSV
        
        **Step 4: Start Over**
        - Click "FIND JOBS" again
        - Resets offset to 0
        - Clears old stack
        - Fresh search begins
        
        ---
        
        ### 💡 Pro Tips
        
        **For Maximum Stack:**
        ```
        Set "Job Count per Batch" to 50
        Click "FIND JOBS" → 50 jobs
        Click "LOAD MORE" → 100 jobs total
        Click "LOAD MORE" → 150 jobs total
        Click "LOAD MORE" → 200 jobs total!
        ```
        
        **For Quality Over Quantity:**
        ```
        Use "Past Week" date filter
        Set batch to 20-30
        Load 3-4 batches (60-120 jobs)
        Manual review easier
        ```
        
        **For Remote Job Hunt:**
        ```
        Select ONLY "Remote" work style
        App auto-sets location to "Remote"
        Stack hundreds of remote opportunities!
        ```
        
        ---
        
        ### ⚠️ What Happens When "Load More" Finds Nothing?
        
        - Shows warning: "You've reached the end!"
        - Offset doesn't increment
        - Existing stack preserved
        - No crash, no data loss
        
        ---
        
        ### 📊 The Power of Stacking
        
        **Why stack instead of one big search?**
        
        1. **API Limits**: Job boards limit results per request
        2. **Speed**: 30 at a time loads faster than 300
        3. **Control**: Stop when you have enough
        4. **Reliability**: Smaller batches = fewer errors
        
        **Example Session:**
        ```
        Search: Software Engineer, NYC
        Batch 1 (offset 0): 30 jobs → Stack: 30
        Batch 2 (offset 30): 30 jobs → Stack: 60
        Batch 3 (offset 60): 28 jobs → Stack: 88
        Batch 4 (offset 90): 0 jobs → End reached
        
        Final: 88 unique jobs ready to download!
        ```
        
        ---
        
        Ready to build your job stack? Fill the sidebar and **FIND JOBS**! 🎯
        """)


if __name__ == "__main__":
    main()
