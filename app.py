import streamlit as st
import json
import os
from datetime import datetime
import re
import warnings
warnings.filterwarnings('ignore')

st.set_page_config(
    page_title="Notes App",
    page_icon="📝",
    layout="wide"
)

st.title("📝 Smart Notes App")
st.markdown("Create, organize and search your notes "
            "with tags, pinning and markdown support.")
st.markdown("---")

# Data persistence
NOTES_FILE = "notes.json"

def load_notes():
    if os.path.exists(NOTES_FILE):
        with open(NOTES_FILE, 'r') as f:
            return json.load(f)
    return []

def save_notes(notes):
    with open(NOTES_FILE, 'w') as f:
        json.dump(notes, f, indent=2)

def generate_id():
    return datetime.now().strftime('%Y%m%d%H%M%S%f')

# Tag colors
TAG_COLORS = {
    'work':      '#3498db',
    'personal':  '#2ecc71',
    'study':     '#9b59b6',
    'ideas':     '#f39c12',
    'important': '#e74c3c',
    'todo':      '#1abc9c',
    'coding':    '#e67e22',
    'other':     '#95a5a6'
}

# Session state
if 'notes'        not in st.session_state:
    st.session_state.notes = load_notes()
if 'editing'      not in st.session_state:
    st.session_state.editing = None
if 'view_note'    not in st.session_state:
    st.session_state.view_note = None

# Sidebar — Create/Edit note
st.sidebar.header("📝 New Note")

title   = st.sidebar.text_input(
    "Title:", placeholder="Note title...")
content = st.sidebar.text_area(
    "Content (supports markdown):",
    height=150,
    placeholder="Write your note here..."
)
tag = st.sidebar.selectbox(
    "Tag:", list(TAG_COLORS.keys()))
pinned = st.sidebar.checkbox("📌 Pin this note")

if st.sidebar.button("💾 Save Note",
                     type="primary"):
    if title.strip() and content.strip():
        note = {
            'id':       generate_id(),
            'title':    title,
            'content':  content,
            'tag':      tag,
            'pinned':   pinned,
            'created':  datetime.now().strftime(
                '%d %b %Y %H:%M'),
            'updated':  datetime.now().strftime(
                '%d %b %Y %H:%M')
        }
        st.session_state.notes.insert(0, note)
        save_notes(st.session_state.notes)
        st.sidebar.success("✅ Note saved!")
        st.rerun()
    else:
        st.sidebar.warning(
            "Please enter title and content.")

st.sidebar.markdown("---")

# Stats
total   = len(st.session_state.notes)
pinned_count = sum(
    1 for n in st.session_state.notes
    if n.get('pinned'))
tags_used = len(set(
    n['tag'] for n in st.session_state.notes))

st.sidebar.markdown("### 📊 Stats")
st.sidebar.metric("Total Notes",   total)
st.sidebar.metric("Pinned",        pinned_count)
st.sidebar.metric("Tags Used",     tags_used)

# Main area tabs
tab1, tab2, tab3 = st.tabs([
    "📋 All Notes",
    "🔍 Search",
    "📊 Analytics"
])

# Tab 1 — All Notes
with tab1:
    if not st.session_state.notes:
        st.info("No notes yet. Create your first "
                "note using the sidebar!")
    else:
        # Filter by tag
        col1, col2 = st.columns([2, 1])
        with col1:
            filter_tag = st.selectbox(
                "Filter by tag:",
                ["All"] + list(TAG_COLORS.keys())
            )
        with col2:
            sort_by = st.selectbox(
                "Sort by:",
                ["Newest", "Oldest",
                 "Title A-Z", "Pinned first"]
            )

        notes = st.session_state.notes.copy()

        # Apply tag filter
        if filter_tag != "All":
            notes = [n for n in notes
                     if n['tag'] == filter_tag]

        # Apply sort
        if sort_by == "Oldest":
            notes = sorted(notes,
                           key=lambda x: x['created'])
        elif sort_by == "Title A-Z":
            notes = sorted(notes,
                           key=lambda x: x['title'])
        elif sort_by == "Pinned first":
            notes = sorted(
                notes,
                key=lambda x: (
                    not x.get('pinned'), x['created'])
            )

        st.markdown(
            f"Showing **{len(notes)}** notes")
        st.markdown("---")

        # Display notes in grid
        cols = st.columns(3)
        for i, note in enumerate(notes):
            with cols[i % 3]:
                tag_color = TAG_COLORS.get(
                    note['tag'], '#95a5a6')
                pin_icon  = "📌 " \
                    if note.get('pinned') else ""

                with st.container():
                    st.markdown(
                        f"<div style='"
                        f"border-left: 4px solid "
                        f"{tag_color}; "
                        f"padding: 10px; "
                        f"border-radius: 4px; "
                        f"margin-bottom: 10px'>"
                        f"<b>{pin_icon}"
                        f"{note['title']}</b><br>"
                        f"<small style='color:gray'>"
                        f"{note['created']}</small>"
                        f"<br><span style='"
                        f"background:{tag_color};"
                        f"color:white;"
                        f"padding:2px 8px;"
                        f"border-radius:10px;"
                        f"font-size:11px'>"
                        f"{note['tag']}</span>"
                        f"</div>",
                        unsafe_allow_html=True
                    )

                    preview = note['content'][:100]
                    if len(note['content']) > 100:
                        preview += "..."
                    st.caption(preview)

                    c1, c2, c3 = st.columns(3)
                    with c1:
                        if st.button(
                            "👁️",
                            key=f"view_{note['id']}"
                        ):
                            st.session_state\
                                .view_note = note['id']
                            st.rerun()
                    with c2:
                        pin_label = "📌" \
                            if not note.get('pinned')\
                            else "📍"
                        if st.button(
                            pin_label,
                            key=f"pin_{note['id']}"
                        ):
                            for n in st.session_state\
                                    .notes:
                                if n['id'] == \
                                        note['id']:
                                    n['pinned'] = \
                                        not n.get(
                                            'pinned',
                                            False)
                            save_notes(
                                st.session_state.notes)
                            st.rerun()
                    with c3:
                        if st.button(
                            "🗑️",
                            key=f"del_{note['id']}"
                        ):
                            st.session_state.notes = [
                                n for n in
                                st.session_state.notes
                                if n['id'] != note['id']
                            ]
                            save_notes(
                                st.session_state.notes)
                            st.rerun()

        # View full note
        if st.session_state.view_note:
            note = next(
                (n for n in st.session_state.notes
                 if n['id'] ==
                 st.session_state.view_note),
                None
            )
            if note:
                st.markdown("---")
                st.markdown(
                    f"### 📖 {note['title']}")
                st.caption(
                    f"Created: {note['created']} | "
                    f"Tag: {note['tag']}"
                )
                st.markdown(note['content'])
                if st.button("Close"):
                    st.session_state.view_note = None
                    st.rerun()

# Tab 2 — Search
with tab2:
    st.markdown("### 🔍 Search Notes")

    search_query = st.text_input(
        "Search by title, content or tag:",
        placeholder="Type to search..."
    )

    if search_query:
        query   = search_query.lower()
        results = [
            n for n in st.session_state.notes
            if query in n['title'].lower()
            or query in n['content'].lower()
            or query in n['tag'].lower()
        ]

        st.markdown(
            f"Found **{len(results)}** results "
            f"for '{search_query}'"
        )

        if results:
            for note in results:
                tag_color = TAG_COLORS.get(
                    note['tag'], '#95a5a6')
                with st.expander(
                    f"📝 {note['title']} "
                    f"— {note['tag'].upper()}"
                ):
                    st.caption(
                        f"Created: {note['created']}")

                    # Highlight search term
                    highlighted = note['content']\
                        .replace(
                            search_query,
                            f"**{search_query}**"
                        )
                    st.markdown(highlighted)

                    if st.button(
                        "🗑️ Delete",
                        key=f"sdel_{note['id']}"
                    ):
                        st.session_state.notes = [
                            n for n in
                            st.session_state.notes
                            if n['id'] != note['id']
                        ]
                        save_notes(
                            st.session_state.notes)
                        st.rerun()
        else:
            st.info(
                f"No notes found for "
                f"'{search_query}'")
    else:
        st.info("Type something to search "
                "through your notes.")

# Tab 3 — Analytics
with tab3:
    st.markdown("### 📊 Notes Analytics")

    if not st.session_state.notes:
        st.info("Create some notes to see analytics!")
    else:
        import matplotlib.pyplot as plt
        import pandas as pd

        notes_df = pd.DataFrame(
            st.session_state.notes)

        col1, col2 = st.columns(2)

        with col1:
            st.markdown("#### Notes by Tag")
            tag_counts = notes_df['tag']\
                .value_counts()
            fig, ax    = plt.subplots(
                figsize=(6, 4))
            colors     = [
                TAG_COLORS.get(t, '#95a5a6')
                for t in tag_counts.index
            ]
            ax.pie(tag_counts.values,
                   labels=tag_counts.index,
                   colors=colors,
                   autopct='%1.1f%%',
                   startangle=90,
                   wedgeprops={
                       'edgecolor': 'white'})
            ax.set_title('Distribution by Tag',
                         fontsize=12)
            plt.tight_layout()
            st.pyplot(fig)

        with col2:
            st.markdown("#### Tag Summary")
            tag_summary = notes_df.groupby(
                'tag').size().reset_index()
            tag_summary.columns = ['Tag', 'Count']
            tag_summary = tag_summary.sort_values(
                'Count', ascending=False)
            st.dataframe(tag_summary,
                         use_container_width=True,
                         hide_index=True)

            pinned_df = notes_df[
                notes_df['pinned'] == True
            ] if 'pinned' in notes_df.columns \
              else pd.DataFrame()

            st.markdown("#### 📌 Pinned Notes")
            if len(pinned_df) > 0:
                for _, row in pinned_df.iterrows():
                    st.markdown(
                        f"• **{row['title']}** "
                        f"— {row['tag']}"
                    )
            else:
                st.info("No pinned notes yet.")

st.markdown("---")
st.markdown(
    "Built by **Jyotiraditya** | "
    "Smart Notes App | "
    "Your notes are saved locally"
)