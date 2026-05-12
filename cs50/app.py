import os
import asyncio
import threading
from flask import Flask, render_template, request
from flask_socketio import SocketIO, emit
from main import run_agent # We will modify main.py slightly to support this

app = Flask(__name__)
app.config['SECRET_KEY'] = 'cs50_web_voyager'
socketio = SocketIO(app, cors_allowed_origins="*")

@app.route('/')
def index():
    """Renders the main dashboard."""
    return render_template('index.html')

def start_agent_thread(goal, start_url):
    """Runs the agent in a separate thread so the website doesn't freeze."""
    # This function will call your agent and use socketio.emit 
    # to send updates to the frontend.
    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)
    
    # We pass 'socketio' into the agent so it can talk to the UI
    loop.run_until_complete(run_agent(goal, start_url, socketio))
    loop.close()

@socketio.on('start_task')
def handle_start_task(data):
    """Triggered when the user clicks 'Launch Agent' on the website."""
    goal = data['goal']
    url = data['url']
    
    emit('status', {'msg': f'Initializing agent for goal: {goal}...'})
    
    # Start the agent in the background
    thread = threading.Thread(target=start_agent_thread, args=(goal, url))
    thread.start()

if __name__ == '__main__':
    socketio.run(app, debug=True)