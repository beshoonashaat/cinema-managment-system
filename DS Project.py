import streamlit as st
import random
import pandas as pd

# --- 1. Movie Class Definition ---
class Movie:
    def __init__(self, title, genre, duration, available_seats, price):
        self.title = title
        self.genre = genre
        self.duration = duration
        self.available_seats = available_seats
        self.price = price

# --- 2. Ticket Class ---
class Ticket:
    def __init__(self, ticket_id, movie_obj, customer_name, seat_number, show_time):
        self.ticket_id = ticket_id
        self.movie = movie_obj
        self.customer_name = customer_name
        self.seat_number = seat_number
        self.show_time = show_time

# --- 3. Session State Initialization ---
def initialize_data():
    if 'movie_list' not in st.session_state:
        titles = ["Inception", "The Dark Knight", "Interstellar", "Avatar", "Joker", 
                  "The Avengers", "Gladiator", "The Matrix", "Titanic", "Spider-Man"]
        st.session_state.movie_list = [
            Movie(t, "Action/Sci-Fi", f"{random.randint(90, 180)} min", random.randint(1, 20), random.randint(10, 25))
            for t in titles
        ]
    
    if 'issued_tickets' not in st.session_state:
        st.session_state.issued_tickets = []

initialize_data()

# --- 4. UI Layout ---
st.set_page_config(page_title="Cinema Management", layout="wide")
st.title("🎬 Cinema Management System")

# Movie Inventory Table
st.subheader("Current Movie Schedule")
movie_display_data = [{
    "Title": m.title, 
    "Genre": m.genre,
    "Duration": m.duration,
    "Seats Available": m.available_seats, 
    "Price": f"${m.price}.00"
} for m in st.session_state.movie_list]
st.table(movie_display_data)

st.divider()

# --- 5. Booking Section ---
st.subheader("🎟️ New Reservation")
col1, col2 = st.columns(2)

with col1:
    cust_name = st.text_input("Customer Name:")
    movie_titles = [m.title for m in st.session_state.movie_list]
    selected_title = st.selectbox("Select Movie:", movie_titles)

with col2:
    seat_choice = st.text_input("Seat Number (e.g., A1):").strip().upper()
    time_choice = st.selectbox("Show Time:", ["03:00 PM", "07:00 PM", "10:00 PM"])

if st.button("Confirm Booking", use_container_width=True):
    if cust_name and seat_choice:
        movie_obj = next(m for m in st.session_state.movie_list if m.title == selected_title)
        
        # Validation: Same seat for same movie
        is_seat_taken = any(
            t.movie.title == selected_title and t.seat_number == seat_choice 
            for t in st.session_state.issued_tickets
        )

        if is_seat_taken:
            st.error(f"❌ Seat {seat_choice} is already booked for {selected_title}.")
        elif movie_obj.available_seats <= 0:
            st.error("❌ Sold out!")
        else:
            # Create Ticket
            t_id = random.randint(1000, 9999)
            new_ticket = Ticket(t_id, movie_obj, cust_name, seat_choice, time_choice)
            
            # Update Inventory
            movie_obj.available_seats -= 1
            st.session_state.issued_tickets.append(new_ticket)
            
            st.success(f"✅ Ticket {t_id} issued for {cust_name}!")
            st.rerun()
    else:
        st.warning("Please fill in all fields.")

st.divider()

# --- 6. Booked Tickets Display ---
st.subheader("📋 Booked Tickets Log")

if st.session_state.issued_tickets:
    # Convert ticket objects to a list of dictionaries for Pandas
    ticket_log = []
    for t in st.session_state.issued_tickets:
        ticket_log.append({
            "Ticket ID": t.ticket_id,
            "Customer": t.customer_name,
            "Movie": t.movie.title,
            "Seat": t.seat_number,
            "Time": t.show_time
        })
    
    # Display using a clean Dataframe
    df = pd.DataFrame(ticket_log)
    st.dataframe(df, use_container_width=True, hide_index=True)

    # Optional: Cancel Ticket Feature
    with st.expander("Cancel a Ticket"):
        cancel_id = st.selectbox("Select Ticket ID to Cancel:", [t.ticket_id for t in st.session_state.issued_tickets])
        if st.button("Cancel Reservation"):
            for t in st.session_state.issued_tickets:
                if t.ticket_id == cancel_id:
                    # Return seat to movie inventory
                    t.movie.available_seats += 1
                    st.session_state.issued_tickets.remove(t)
                    st.toast(f"Ticket {cancel_id} cancelled.")
                    st.rerun()
else:
    st.info("No tickets have been booked yet.")