import streamlit as st
import os
import json

# Folder to store world data
DATA_FOLDER = "worlds"
os.makedirs(DATA_FOLDER, exist_ok=True)

st.set_page_config(page_title="A.R. Worldbuilder V2", layout="centered")

st.title("🌍 A.R. Worldbuilder V2")
st.markdown("Create and manage your story worlds on the go. Now with save/load and delete support.")

# Load all existing worlds
def list_worlds():
    return [f[:-5] for f in os.listdir(DATA_FOLDER) if f.endswith(".json")]

# Load world data
def load_world_data(world_name):
    filepath = os.path.join(DATA_FOLDER, f"{world_name}.json")
    if os.path.exists(filepath):
        with open(filepath, "r") as f:
            return json.load(f)
    return []

# Save world data
def save_world_data(world_name, data):
    filepath = os.path.join(DATA_FOLDER, f"{world_name}.json")
    with open(filepath, "w") as f:
        json.dump(data, f, indent=2)

# Sidebar - Select or create a world
st.sidebar.header("📁 World Manager")
worlds = list_worlds()
selected_world = st.sidebar.selectbox("Select a World", [""] + worlds)
new_world = st.sidebar.text_input("Or Create New World")

if st.sidebar.button("🌍 Load/Create World"):
    if new_world:
        selected_world = new_world
        if selected_world not in worlds:
            save_world_data(selected_world, [])
    if selected_world:
        st.session_state.current_world = selected_world
        st.session_state.world_elements = load_world_data(selected_world)
        st.rerun()

# Main UI
if "current_world" in st.session_state:
    st.subheader(f"🪐 Current World: {st.session_state.current_world}")
    
    # Add new element
    with st.expander("➕ Add New Element"):
        name = st.text_input("Name")
        category = st.selectbox("Category", ["Location", "Character", "Event", "Faction", "Object", "Scene", "Custom"])
        description = st.text_area("Description")

        if st.button("Add Element"):
            new_entry = {
                "name": name,
                "type": category,
                "description": description
            }
            st.session_state.world_elements.append(new_entry)
            save_world_data(st.session_state.current_world, st.session_state.world_elements)
            st.success(f"Added {name} to {st.session_state.current_world}")

    # Display all elements
    if st.session_state.world_elements:
        st.markdown("## 🗂️ Elements")
        for i, e in enumerate(st.session_state.world_elements):
            st.markdown(f"""### {e['name']}  
**Type:** {e['type']}""")
            st.markdown(e['description'])

            col1, col2 = st.columns([6,1])
            with col2:
                if st.button("🗑️", key=f"del_{i}"):
                    st.session_state.world_elements.pop(i)
                    save_world_data(st.session_state.current_world, st.session_state.world_elements)
                    st.experimental_rerun()

            st.markdown("---")

    # Save manually
    if st.button("💾 Save World"):
        save_world_data(st.session_state.current_world, st.session_state.world_elements)
        st.success("World saved successfully.")

    # Download data
    st.download_button(
        label="⬇️ Download World JSON",
        data=json.dumps(st.session_state.world_elements, indent=2),
        file_name=f"{st.session_state.current_world}.json",
        mime="application/json"
    )

    # Upload data
    uploaded = st.file_uploader("📤 Upload World JSON", type="json")
    if uploaded:
        uploaded_data = json.load(uploaded)
        st.session_state.world_elements = uploaded_data
        save_world_data(st.session_state.current_world, uploaded_data)
        st.success("World data uploaded and saved.")
else:
    st.info("Select or create a world to get started.")
