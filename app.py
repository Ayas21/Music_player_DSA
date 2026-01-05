import streamlit as st
import uuid
import random
import time
from io import BytesIO

# ==========================================
# 1. Abstract Data Types (ADTs) Implementation
# ==========================================

class Song:
    """
    Represents a Song object.
    Stores metadata and actual audio file data.
    """
    def __init__(self, title, artist, duration, file_data=None):
        self.id = str(uuid.uuid4())
        self.title = title
        self.artist = artist
        self.duration = duration
        self.file_data = file_data  # Bytes of the audio file

    def __repr__(self):
        return f"{self.title} - {self.artist} ({self.duration})"

class Node:
    """
    Node class for the Linked List.
    """
    def __init__(self, data):
        self.data = data
        self.next = None

class LinkedList:
    """
    Linked List ADT for managing the Playlist order.
    """
    def __init__(self):
        self.head = None
        self.size = 0

    def append(self, song):
        new_node = Node(song)
        if not self.head:
            self.head = new_node
        else:
            current = self.head
            while current.next:
                current = current.next
            current.next = new_node
        self.size += 1

    def remove(self, song_id):
        current = self.head
        prev = None
        while current:
            if current.data.id == song_id:
                if prev:
                    prev.next = current.next
                else:
                    self.head = current.next
                self.size -= 1
                return True
            prev = current
            current = current.next
        return False
    
    def clear(self):
        self.head = None
        self.size = 0

    def get_all_songs(self):
        songs = []
        current = self.head
        while current:
            songs.append(current.data)
            current = current.next
        return songs

    def swap_nodes(self, index1, index2):
        if index1 == index2 or index1 < 0 or index2 < 0 or index1 >= self.size or index2 >= self.size:
            return

        prev1 = None
        curr1 = self.head
        for _ in range(index1):
            prev1 = curr1
            curr1 = curr1.next

        prev2 = None
        curr2 = self.head
        for _ in range(index2):
            prev2 = curr2
            curr2 = curr2.next

        if not curr1 or not curr2:
            return

        if prev1:
            prev1.next = curr2
        else:
            self.head = curr2

        if prev2:
            prev2.next = curr1
        else:
            self.head = curr1

        temp = curr1.next
        curr1.next = curr2.next
        curr2.next = temp

class Stack:
    """
    Stack ADT (LIFO).
    Used for History (Previous button) and Stack Play mode.
    """
    def __init__(self):
        self.items = []

    def push(self, item):
        self.items.append(item)

    def pop(self):
        if not self.is_empty():
            return self.items.pop()
        return None

    def peek(self):
        if not self.is_empty():
            return self.items[-1]
        return None

    def is_empty(self):
        return len(self.items) == 0

    def size(self):
        return len(self.items)

class Queue:
    """
    Queue ADT (FIFO).
    Used for Sequential Play mode.
    """
    def __init__(self):
        self.items = []

    def enqueue(self, item):
        self.items.append(item)

    def dequeue(self):
        if not self.is_empty():
            return self.items.pop(0)
        return None
    
    def push_front(self, item):
        """Helper to put song back to front (for Previous functionality logic)"""
        self.items.insert(0, item)

    def is_empty(self):
        return len(self.items) == 0

    def size(self):
        return len(self.items)

# ==========================================
# 2. Application Logic & Helper Functions
# ==========================================

def init_session_state():
    if 'song_library' not in st.session_state:
        st.session_state.song_library = {}
        
    if 'playlists' not in st.session_state:
        st.session_state.playlists = {}
        st.session_state.playlists["My Favorites"] = LinkedList()

    if 'current_playlist_name' not in st.session_state:
        st.session_state.current_playlist_name = "My Favorites"

    if 'playback_queue' not in st.session_state:
        st.session_state.playback_queue = Queue()
    
    if 'history_stack' not in st.session_state:
        st.session_state.history_stack = Stack()

    if 'current_song' not in st.session_state:
        st.session_state.current_song = None

    if 'playing' not in st.session_state:
        st.session_state.playing = False

def add_uploaded_song(file):
    if file is not None:
        title = file.name.split('.')[0]
        song = Song(title, "Unknown Artist", "Unknown", file_data=file.getvalue())
        st.session_state.song_library[song.id] = song
        st.success(f"Uploaded '{title}' to Library!")
        return song.id
    return None

def create_playlist(name):
    if name and name not in st.session_state.playlists:
        st.session_state.playlists[name] = LinkedList()
        st.success(f"Playlist '{name}' created!")
    elif name in st.session_state.playlists:
        st.warning("Playlist already exists!")

def add_song_to_playlist(playlist_name, song_id):
    if playlist_name in st.session_state.playlists and song_id in st.session_state.song_library:
        song = st.session_state.song_library[song_id]
        st.session_state.playlists[playlist_name].append(song)
        st.toast(f"Added {song.title} to {playlist_name}")

def remove_song_from_playlist(playlist_name, song_id):
    if playlist_name in st.session_state.playlists:
        if st.session_state.playlists[playlist_name].remove(song_id):
            st.toast("Song removed.")
            st.rerun()

def clear_playlist(playlist_name):
    if playlist_name in st.session_state.playlists:
        st.session_state.playlists[playlist_name].clear()
        st.toast("Playlist cleared!")
        st.rerun()

def load_playlist_to_queue(playlist_name, shuffle=False):
    pl = st.session_state.playlists[playlist_name]
    songs = pl.get_all_songs()
    
    if shuffle:
        random.shuffle(songs)
    
    st.session_state.playback_queue = Queue()
    for song in songs:
        st.session_state.playback_queue.enqueue(song)
    
    # Clear history when starting new playlist
    st.session_state.history_stack = Stack()

def play_next():
    if st.session_state.current_song:
        st.session_state.history_stack.push(st.session_state.current_song)
    
    next_song = st.session_state.playback_queue.dequeue()
    st.session_state.current_song = next_song
    
    if not next_song:
        st.session_state.playing = False
        st.toast("End of Playlist")
    else:
        st.session_state.playing = True

def play_previous():
    prev_song = st.session_state.history_stack.pop()
    
    if prev_song:
        if st.session_state.current_song:
            st.session_state.playback_queue.push_front(st.session_state.current_song)
            
        st.session_state.current_song = prev_song
        st.session_state.playing = True
    else:
        st.toast("No previous song in history")

def play_shuffle_action():
    if st.session_state.current_playlist_name:
        load_playlist_to_queue(st.session_state.current_playlist_name, shuffle=True)
        play_next()

# ==========================================
# 3. UI & Main Execution (Redesigned)
# ==========================================

st.set_page_config(page_title="SonicFlow", layout="wide", page_icon="🎵")

# Glassmorphism & Modern Dark Theme CSS
st.markdown("""<style>
    @import url('https://fonts.googleapis.com/css2?family=Poppins:wght@300;400;600;700&display=swap');

    /* Global Reset & Body */
    .stApp {
        background: linear-gradient(120deg, #0f0c29, #302b63, #24243e);
        color: #ffffff;
        font-family: 'Poppins', sans-serif;
    }

    /* Sidebar Styling */
    section[data-testid="stSidebar"] {
        background-color: rgba(15, 12, 41, 0.85);
        backdrop-filter: blur(10px);
        border-right: 1px solid rgba(255, 255, 255, 0.1);
    }

    /* Headings */
    h1, h2, h3, h4, h5, h6 {
        color: #ffffff;
        font-weight: 700;
        text-shadow: 0 2px 4px rgba(0,0,0,0.3);
    }

    /* Buttons - Modern Gradient */
    .stButton > button {
        background: linear-gradient(90deg, #ff00cc 0%, #333399 100%);
        color: white;
        border: none;
        border-radius: 25px;
        padding: 0.6rem 1.5rem;
        font-weight: 600;
        letter-spacing: 0.5px;
        transition: all 0.3s ease;
        box-shadow: 0 4px 15px rgba(0, 0, 0, 0.2);
    }
    .stButton > button:hover {
        transform: translateY(-2px) scale(1.02);
        box-shadow: 0 6px 20px rgba(255, 0, 204, 0.4);
    }
    .stButton > button:active {
        transform: translateY(1px);
    }

    /* Secondary/Icon Buttons (Clear, Remove, Move) */
    button[kind="secondary"] {
        background: rgba(255, 255, 255, 0.1) !important;
        border: 1px solid rgba(255, 255, 255, 0.2) !important;
    }

    /* Inputs & Selectboxes */
    .stTextInput > div > div > input, .stSelectbox > div > div > div {
        background-color: rgba(255, 255, 255, 0.05);
        color: white;
        border: 1px solid rgba(255, 255, 255, 0.1);
        border-radius: 12px;
    }
    .stTextInput > div > div > input:focus {
        border-color: #ff00cc;
        box-shadow: 0 0 10px rgba(255, 0, 204, 0.2);
    }

    /* Song Card (Glassmorphism) */
    .song-card {
        background: rgba(255, 255, 255, 0.05);
        backdrop-filter: blur(10px);
        border-radius: 16px;
        padding: 15px 20px;
        margin-bottom: 12px;
        border: 1px solid rgba(255, 255, 255, 0.05);
        display: flex;
        align-items: center;
        justify-content: space-between;
        transition: background 0.3s;
    }
    .song-card:hover {
        background: rgba(255, 255, 255, 0.1);
        border-color: rgba(255, 255, 255, 0.2);
    }

    /* Player Card */
    .player-card {
        background: rgba(0, 0, 0, 0.3);
        backdrop-filter: blur(20px);
        border-radius: 24px;
        padding: 30px;
        text-align: center;
        border: 1px solid rgba(255, 255, 255, 0.1);
        box-shadow: 0 8px 32px 0 rgba(0, 0, 0, 0.37);
    }

    /* Album Art Placeholder */
    .album-art {
        width: 180px;
        height: 180px;
        border-radius: 20px;
        background: linear-gradient(45deg, #12c2e9, #c471ed, #f64f59);
        margin: 0 auto 20px;
        display: flex;
        align-items: center;
        justify-content: center;
        font-size: 4rem;
        box-shadow: 0 10px 30px rgba(0,0,0,0.5);
        animation: float 6s ease-in-out infinite;
    }
    @keyframes float {
        0% { transform: translateY(0px); }
        50% { transform: translateY(-10px); }
        100% { transform: translateY(0px); }
    }

    /* Scrollbar */
    ::-webkit-scrollbar {
        width: 8px;
    }
    ::-webkit-scrollbar-track {
        background: rgba(0,0,0,0.1);
    }
    ::-webkit-scrollbar-thumb {
        background: rgba(255,255,255,0.2);
        border-radius: 4px;
    }
    ::-webkit-scrollbar-thumb:hover {
        background: rgba(255,255,255,0.4);
    }
</style>
""", unsafe_allow_html=True)

init_session_state()

# --- Sidebar ---
with st.sidebar:
    st.markdown("## 🎵 SonicFlow")
    st.markdown("---")
    
    with st.expander("📤 Upload New Song", expanded=True):
        uploaded_file = st.file_uploader("Drop your MP3 here", type=['mp3', 'wav', 'ogg'])
        if uploaded_file:
            if st.button("Save to Library", use_container_width=True):
                add_uploaded_song(uploaded_file)

    st.markdown("### 📚 Your Library")
    if not st.session_state.song_library:
        st.caption("Library is empty. Upload some tunes!")
    else:
        for s_id, song in st.session_state.song_library.items():
            st.markdown(f"""
            <div style="padding: 10px; background: rgba(255,255,255,0.03); border-radius: 8px; margin-bottom: 8px; border-left: 3px solid #ff00cc;">
                <div style="font-weight: 600; font-size: 0.95rem;">{song.title}</div>
                <div style="font-size: 0.8rem; color: #aaa;">{song.artist}</div>
            </div>
            """, unsafe_allow_html=True)

# --- Main Layout ---
# Using a 7:4 ratio for Playlist vs Player
col_playlist, col_player = st.columns([7, 4])

with col_playlist:
    st.markdown("### 🎧 My Playlists")
    
    # Top Bar: Create & Select
    c1, c2 = st.columns([1, 1])
    with c1:
        new_pl_name = st.text_input("New Playlist Name", placeholder="e.g., Gym Mix")
        if st.button("Create Playlist"):
            create_playlist(new_pl_name)
    with c2:
        playlist_names = list(st.session_state.playlists.keys())
        selected_pl_name = st.selectbox("Current Playlist", playlist_names, index=0 if playlist_names else None)

    if selected_pl_name:
        st.session_state.current_playlist_name = selected_pl_name
        current_pl = st.session_state.playlists[selected_pl_name]

        st.markdown("---")
        
        # Add Song Section
        c_add1, c_add2 = st.columns([3, 1])
        with c_add1:
            song_options = {s.title: s.id for s in st.session_state.song_library.values()}
            selected_song_title = st.selectbox("Select song to add", list(song_options.keys()), label_visibility="collapsed", placeholder="Choose a song...")
        with c_add2:
            if st.button("➕ Add", use_container_width=True):
                if selected_song_title:
                    add_song_to_playlist(selected_pl_name, song_options[selected_song_title])
                    st.rerun()

        # Playlist Content
        st.markdown(f"#### 📜 {selected_pl_name}")
        
        songs_in_pl = current_pl.get_all_songs()
        if not songs_in_pl:
            st.info("This playlist is empty. Add some songs to get the party started!")
        else:
            # Clear Button
            if st.button("🗑️ Clear All", type="secondary"):
                clear_playlist(selected_pl_name)

            # Song List
            for i, song in enumerate(songs_in_pl):
                # Custom HTML for the card look
                st.markdown(f"""
                <div class="song-card">
                    <div style="display: flex; align-items: center; gap: 15px;">
                        <div style="background: rgba(255,255,255,0.1); width: 30px; height: 30px; border-radius: 50%; display: flex; align-items: center; justify-content: center; font-weight: bold; font-size: 0.8rem;">{i+1}</div>
                        <div>
                            <div style="font-weight: 600;">{song.title}</div>
                            <div style="font-size: 0.8rem; color: #ccc;">{song.artist}</div>
                        </div>
                    </div>
                </div>
                """, unsafe_allow_html=True)
                
                # Action Buttons (Row below the card or inline if screen allows, keeping it simple with columns here)
                # To make it look integrated, we put buttons in a small row below or next to it. 
                # Streamlit layout limitation: we use columns for buttons.
                b1, b2, b3, b4 = st.columns([1, 1, 1, 5])
                with b1:
                    if i > 0 and st.button("⬆", key=f"up_{i}"):
                        current_pl.swap_nodes(i, i-1)
                        st.rerun()
                with b2:
                    if i < len(songs_in_pl) - 1 and st.button("⬇", key=f"down_{i}"):
                        current_pl.swap_nodes(i, i+1)
                        st.rerun()
                with b3:
                    if st.button("❌", key=f"del_{song.id}_{i}"):
                        remove_song_from_playlist(selected_pl_name, song.id)
                st.markdown("<div style='margin-bottom: 10px;'></div>", unsafe_allow_html=True)

with col_player:
    st.markdown("<br><br>", unsafe_allow_html=True) # Spacing
    
    # Player Card Container
    with st.container():
        st.markdown('<div class="player-card">', unsafe_allow_html=True)
        
        # Album Art
        st.markdown('<div class="album-art">💿</div>', unsafe_allow_html=True)
        
        # Now Playing Info
        if st.session_state.current_song:
            st.markdown(f"<h3>{st.session_state.current_song.title}</h3>", unsafe_allow_html=True)
            st.markdown(f"<p style='color: #aaa;'>{st.session_state.current_song.artist}</p>", unsafe_allow_html=True)
        else:
            st.markdown("<h3>No Song Playing</h3>", unsafe_allow_html=True)
            st.markdown("<p style='color: #aaa;'>Select a playlist to start</p>", unsafe_allow_html=True)

        st.markdown("---")

        # Controls
        if selected_pl_name:
            c_prev, c_play, c_next = st.columns(3)
            with c_prev:
                if st.button("⏮️", use_container_width=True):
                    play_previous()
                    st.rerun()
            with c_play:
                if st.button("▶️", use_container_width=True):
                    load_playlist_to_queue(selected_pl_name)
                    play_next()
                    st.rerun()
            with c_next:
                if st.button("⏭️", use_container_width=True):
                    play_next()
                    st.rerun()
            
            if st.button("🔀 Shuffle Play", use_container_width=True):
                play_shuffle_action()
                st.rerun()

        # Audio Element
        if st.session_state.current_song and st.session_state.current_song.file_data:
            st.audio(st.session_state.current_song.file_data, format='audio/mp3')
        
        st.markdown('</div>', unsafe_allow_html=True) # End player-card

# Footer
st.markdown("<br><hr><div style='text-align: center; color: rgba(255,255,255,0.3); font-size: 0.8rem;'>SonicFlow • Built with Streamlit & Python ADTs</div>", unsafe_allow_html=True)
