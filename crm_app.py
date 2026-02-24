import streamlit as st
import pandas as pd
import sqlite3
from datetime import datetime

# Connessione al database locale
conn = sqlite3.connect("crm.db")
c = conn.cursor()

# Creazione tabelle
c.execute('''CREATE TABLE IF NOT EXISTS contacts
             (id INTEGER PRIMARY KEY, name TEXT, email TEXT, phone TEXT, created_at TEXT)''')
c.execute('''CREATE TABLE IF NOT EXISTS opportunities
             (id INTEGER PRIMARY KEY, title TEXT, stage TEXT, contact_id INTEGER, created_at TEXT)''')
conn.commit()

# Funzioni
def add_contact(name, email, phone):
    c.execute("INSERT INTO contacts (name,email,phone,created_at) VALUES (?,?,?,?)",
              (name,email,phone,str(datetime.now())))
    conn.commit()

def get_contacts():
    df = pd.read_sql("SELECT * FROM contacts", conn)
    return df

def add_opportunity(title, stage, contact_id):
    c.execute("INSERT INTO opportunities (title,stage,contact_id,created_at) VALUES (?,?,?,?)",
              (title,stage,contact_id,str(datetime.now())))
    conn.commit()

def get_opportunities():
    df = pd.read_sql("SELECT o.id,o.title,o.stage,c.name AS contact FROM opportunities o LEFT JOIN contacts c ON o.contact_id=c.id", conn)
    return df

# Interfaccia Streamlit
st.title("Mini CRM")

menu = st.sidebar.selectbox("Menu", ["Contacts", "Opportunities", "Dashboard"])

if menu == "Contacts":
    st.header("Add Contact")
    name = st.text_input("Name")
    email = st.text_input("Email")
    phone = st.text_input("Phone")
    if st.button("Add Contact"):
        add_contact(name,email,phone)
        st.success("Contact added!")

    st.subheader("All Contacts")
    st.dataframe(get_contacts())

elif menu == "Opportunities":
    st.header("Add Opportunity")
    title = st.text_input("Title")
    stage = st.selectbox("Stage", ["New","Contacted","Negotiation","Closed"])
    contacts = get_contacts()
    if len(contacts) > 0:
        contact_id = st.selectbox("Select Contact", contacts['id'].tolist())
        if st.button("Add Opportunity"):
            add_opportunity(title,stage,contact_id)
            st.success("Opportunity added!")
    else:
        st.info("Add at least one contact first.")

    st.subheader("All Opportunities")
    st.dataframe(get_opportunities())

elif menu == "Dashboard":
    st.header("Opportunities per Stage")
    df = get_opportunities()
    st.bar_chart(df['stage'].value_counts())