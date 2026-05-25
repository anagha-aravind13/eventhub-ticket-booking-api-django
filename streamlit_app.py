import json

import requests
import streamlit as st

st.set_page_config(page_title='EventHub UI', layout='wide')
st.title('EventHub API Tester')

base_url = st.sidebar.text_input('API base URL', 'http://127.0.0.1:8000')

if 'access_token' not in st.session_state:
    st.session_state['access_token'] = ''
if 'refresh_token' not in st.session_state:
    st.session_state['refresh_token'] = ''
if 'username' not in st.session_state:
    st.session_state['username'] = ''


def headers():
    token = st.session_state['access_token']
    h = {'Content-Type': 'application/json'}
    if token:
        h['Authorization'] = f'Bearer {token}'
    return h


def api_request(method, path, payload=None):
    url = f'{base_url}{path}'
    try:
        response = requests.request(method, url, headers=headers(), json=payload, timeout=10)
        return response
    except requests.RequestException as exc:
        st.error(f'API request failed: {exc}')
        return None


def show_response(response):
    if response is None:
        return
    st.write('Status code:', response.status_code)
    try:
        st.json(response.json())
    except ValueError:
        st.code(response.text)


st.sidebar.header('Authentication')
with st.sidebar.form('auth_form'):
    auth_tab = st.radio('Action', ['Login', 'Register', 'Refresh Token'])
    username = st.text_input('Username', value=st.session_state['username'])
    password = st.text_input('Password', type='password')
    refresh_token = st.text_input('Refresh token', value=st.session_state['refresh_token'])
    submitted = st.form_submit_button('Submit')

    if submitted:
        if auth_tab == 'Register':
            payload = {'username': username, 'email': f'{username}@example.com', 'password': password}
            response = api_request('POST', '/api/auth/register/', payload)
            show_response(response)
        elif auth_tab == 'Login':
            payload = {'username': username, 'password': password}
            response = api_request('POST', '/api/auth/login/', payload)
            show_response(response)
            if response is not None and response.status_code == 200:
                data = response.json()
                st.session_state['access_token'] = data.get('access', '')
                st.session_state['refresh_token'] = data.get('refresh', '')
                st.session_state['username'] = username
        else:
            payload = {'refresh': refresh_token}
            response = api_request('POST', '/api/auth/refresh/', payload)
            show_response(response)
            if response is not None and response.status_code == 200:
                data = response.json()
                st.session_state['access_token'] = data.get('access', '')

if st.session_state['access_token']:
    st.success('Logged in successfully')
    st.write('Bearer token set in headers')

st.markdown('---')

with st.expander('Event search and listing'):
    search_title = st.text_input('Search title')
    search_venue = st.text_input('Filter venue')
    search_date = st.text_input('Filter date (YYYY-MM-DD)')
    page_number = st.number_input('Page', min_value=1, value=1)
    if st.button('Load events'):
        query = []
        if search_title:
            query.append(f'title={search_title}')
        if search_venue:
            query.append(f'venue={search_venue}')
        if search_date:
            query.append(f'date={search_date}')
        query.append(f'page={page_number}')
        path = '/api/events/' + ('?' + '&'.join(query) if query else '')
        response = api_request('GET', path)
        show_response(response)

with st.expander('Create event (admin only)'):
    create_title = st.text_input('Event title', key='create_title')
    create_description = st.text_area('Description', key='create_description')
    create_venue = st.text_input('Venue', key='create_venue')
    create_total_seats = st.number_input('Total seats', min_value=1, value=10, key='create_total_seats')
    create_event_date = st.text_input('Event date (YYYY-MM-DDTHH:MM:SSZ)', value='2026-07-15T19:00:00Z', key='create_event_date')
    if st.button('Create event'):
        payload = {
            'title': create_title,
            'description': create_description,
            'venue': create_venue,
            'total_seats': create_total_seats,
            'event_date': create_event_date,
        }
        response = api_request('POST', '/api/events/', payload)
        show_response(response)

with st.expander('Create booking'):
    booking_event_id = st.number_input('Event ID', min_value=1, value=1, key='booking_event_id')
    booking_tickets = st.number_input('Tickets', min_value=1, value=1, key='booking_tickets')
    if st.button('Book tickets'):
        payload = {'event_id': booking_event_id, 'tickets_booked': booking_tickets}
        response = api_request('POST', '/api/bookings/', payload)
        show_response(response)

with st.expander('My bookings'):
    if st.button('Load my bookings'):
        response = api_request('GET', '/api/my-bookings/')
        show_response(response)

with st.expander('Cancel booking'):
    cancel_booking_id = st.number_input('Booking ID', min_value=1, value=1, key='cancel_booking_id')
    if st.button('Cancel booking'):
        response = api_request('DELETE', f'/api/bookings/{cancel_booking_id}/')
        show_response(response)
