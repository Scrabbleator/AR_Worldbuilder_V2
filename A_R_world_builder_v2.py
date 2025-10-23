
import streamlit as st
import os
import json

BASE_DIR = os.path.dirname(__file__)
WORLDS_DIR = os.path.join(BASE_DIR, "worlds")
os.makedirs(WORLDS_DIR, exist_ok=True)

def list_worlds():
    return [f.replace(".json", "") for f in os.listdir(WORLDS_DIR) if f.endswith(".json")]

def load_world_data(world_name):
    path = os.path.join(WORLDS_DIR, f"{world_name}.json")
    if os.path.exists(path):
        with open(path, "r") as f:
            return json.load(f)
    return []

def save_world_data(world_name, data):
    path = os.path.join(WORLDS_DIR, f"{world_name}.json")
    with open(path, "w") as f:
        json.dump(data, f, indent=4)

st.set_page_config(page_title="A.R. Worldbuilder V2", layout="centered")

if "current_world" not in st.session_state:
    st.session_state.current_world = None
if "world_elements" not in st.session_state:
    st.session_state.world_elements = []

st.sidebar.title("🌍 World Selector")

worlds = list_worlds()
new_world = st.sidebar.text_input("➕ Create New World")

if new_world:
    if new_world not in worlds:
        st.session_state.current_world = new_world
        st.session_state.world_elements = []
        save_world_data(new_world, [])
        st.rerun()
    else:
        st.sidebar.warning("World already exists!")

selected_world = st.sidebar.selectbox("🌐 Select Existing World", ["-- Select --"] + worlds)

if selected_world != "-- Select --" and selected_world != st.session_state.current_world:
    st.session_state.current_world = selected_world
    st.session_state.world_elements = load_world_data(selected_world)
    st.rerun()

if not st.session_state.current_world:
    st.title("🌍 A.R. Worldbuilder V2")
    st.info("Please select or create a world from the sidebar to get started.")
    st.stop()

st.title(f"🌍 {st.session_state.current_world}")
page = st.sidebar.radio("📂 Navigate", ["📘 View World", "📝 Add Entry", "💾 Save / Load"])

if page == "📘 View World":
    st.subheader("Entries")
    if st.session_state.world_elements:
        for e in st.session_state.world_elements:
            st.markdown(f"### {e['name']}  
**Type:** {e['type']}")
            st.markdown(e['description'])
            st.markdown("---")
    else:
        st.info("No entries yet.")

elif page == "📝 Add Entry":
    st.subheader("Add Entry")
    name = st.text_input("Name")
    categories = ["Location", "Character", "Faction", "Event", "Object", "Scene", "Belief System", "Concept", "Note / Wildcard"]
    type_selected = st.selectbox("Category", categories)
    description = st.text_area("Description", height=150)

    if st.button("✅ Save Entry"):
        if name and description:
            new_element = {"name": name, "type": type_selected, "description": description}
            st.session_state.world_elements.append(new_element)
            save_world_data(st.session_state.current_world, st.session_state.world_elements)
            st.success("Entry saved!")
            st.rerun()
        else:
            st.warning("Name and description required.")

elif page == "💾 Save / Load":
    st.subheader("Save & Load Options")

    if st.button("💾 Save Now"):
        save_world_data(st.session_state.current_world, st.session_state.world_elements)
        st.success("Saved!")

    uploaded_file = st.file_uploader("📂 Load a JSON world file", type="json")
    if uploaded_file is not None:
        data = json.load(uploaded_file)
        st.session_state.world_elements = data
        save_world_data(st.session_state.current_world, data)
        st.success("World loaded!")
        st.rerun()

    st.download_button(
        "⬇️ Download Current World",
        data=json.dumps(st.session_state.world_elements, indent=4),
        file_name=f"{st.session_state.current_world}.json",
        mime="application/json"
    )
