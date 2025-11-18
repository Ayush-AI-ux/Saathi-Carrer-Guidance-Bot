# import os
# import json
# import pandas as pd
# import numpy as np
# from datetime import datetime
# import google.generativeai as genai
# from dotenv import load_dotenv
# import tkinter as tk
# from tkinter import scrolledtext, messagebox, ttk
# import sqlite3

# load_dotenv()

# genai.configure(api_key=os.getenv("GEMINI_API_KEY"))

# def setup_database():
#     conn = sqlite3.connect('career_guidance.db')
#     cursor = conn.cursor()

#     cursor.execute('''
#     CREATE TABLE IF NOT EXISTS users (
#         id INTEGER PRIMARY KEY AUTOINCREMENT,
#         name TEXT,
#         email TEXT UNIQUE,
#         grade TEXT,
#         created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
#     )
#     ''')

#     cursor.execute('''
#     CREATE TABLE IF NOT EXISTS profiles (
#         id INTEGER PRIMARY KEY AUTOINCREMENT,
#         user_id INTEGER,
#         interests TEXT,
#         strengths TEXT,
#         subjects TEXT,
#         academic_performance TEXT,
#         personality_traits TEXT,
#         FOREIGN KEY (user_id) REFERENCES users (id)
#     )
#     ''')
    
#     cursor.execute('''
#     CREATE TABLE IF NOT EXISTS conversations (
#         id INTEGER PRIMARY KEY AUTOINCREMENT,
#         user_id INTEGER,
#         timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
#         user_message TEXT,
#         bot_response TEXT,
#         FOREIGN KEY (user_id) REFERENCES users (id)
#     )
#     ''')

#     cursor.execute('''
#     CREATE TABLE IF NOT EXISTS bookmarks (
#         id INTEGER PRIMARY KEY AUTOINCREMENT,
#         user_id INTEGER,
#         type TEXT,  -- career, course, or college
#         name TEXT,
#         details TEXT,
#         timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
#         FOREIGN KEY (user_id) REFERENCES users (id)
#     )
#     ''')
    
#     conn.commit()
#     conn.close()

# class CareerDataHandler:
#     def __init__(self):
#         self.load_career_data()
    
#     def load_career_data(self):
#         """
#         Load career data from O*NET dataset
#         For simplicity, we'll use a simplified version of O*NET data
#         In a production environment, you would download the full dataset
#         """
#         try:
#             self.career_data = pd.read_csv('onet_career_data.csv')
#         except FileNotFoundError:
#             print("Creating sample career data...")
#             data = {
#                 'Code': ['15-1252.00', '29-1141.00', '13-2011.00', '25-2021.00', '17-2112.00'],
#                 'Title': ['Software Developer', 'Registered Nurse', 'Accountant', 'Elementary School Teacher', 'Industrial Engineer'],
#                 'Description': [
#                     'Develop applications and systems to meet user needs',
#                     'Provide patient care and coordinate treatments',
#                     'Prepare and examine financial records and ensure accuracy',
#                     'Educate young students and develop their foundational skills',
#                     'Optimize complex processes and systems in industrial settings'
#                 ],
#                 'Education': ['Bachelor\'s', 'Bachelor\'s', 'Bachelor\'s', 'Bachelor\'s', 'Bachelor\'s'],
#                 'Median_Salary': [110140, 77600, 73560, 61350, 88950],
#                 'Growth_Rate': [22, 9, 7, 4, 10],
#                 'Skills': [
#                     'programming,problem-solving,critical thinking,communication',
#                     'patient care,critical thinking,communication,detail-oriented',
#                     'mathematics,attention to detail,analytical thinking,communication',
#                     'communication,patience,creativity,organization',
#                     'mathematics,critical thinking,problem-solving,communication'
#                 ],
#                 'Interests': [
#                     'technology,computers,problem-solving,mathematics',
#                     'healthcare,helping others,science,medicine',
#                     'mathematics,business,organization,analysis',
#                     'teaching,children,creativity,communication',
#                     'optimization,technology,systems,analysis'
#                 ]
#             }
#             self.career_data = pd.DataFrame(data)
#             self.career_data.to_csv('onet_career_data.csv', index=False)
    
#     def get_careers_by_interests(self, interests_list):
#         """
#         Match careers to student interests
#         """
#         matches = []
#         for _, career in self.career_data.iterrows():
#             career_interests = career['Interests'].split(',')
#             match_score = sum(1 for interest in interests_list if any(i in interest.lower() for i in career_interests))
#             if match_score > 0:
#                 matches.append((career['Title'], match_score, career['Description'], career['Median_Salary']))
        
#         matches.sort(key=lambda x: x[1], reverse=True)
#         return matches
    
#     def get_careers_by_skills(self, skills_list):
#         """
#         Match careers to student skills/strengths
#         """
#         matches = []
#         for _, career in self.career_data.iterrows():
#             career_skills = career['Skills'].split(',')
#             match_score = sum(1 for skill in skills_list if any(s in skill.lower() for s in career_skills))
#             if match_score > 0:
#                 matches.append((career['Title'], match_score, career['Description'], career['Median_Salary']))
                
#         matches.sort(key=lambda x: x[1], reverse=True)
#         return matches
    
#     def get_growing_careers(self, limit=5):
#         """
#         Get careers with highest growth rates
#         """
#         top_growing = self.career_data.sort_values('Growth_Rate', ascending=False).head(limit)
#         return [(row['Title'], row['Growth_Rate'], row['Description'], row['Median_Salary']) 
#                 for _, row in top_growing.iterrows()]

# class CareerChatbot:
#     def __init__(self):
#         self.career_data = CareerDataHandler()
#         self.conversation_history = []
#         self.current_user = None
#         self.profile_complete = False
#         self.profile_data = {}
        
#         self.system_prompt = """
#         You are a professional career counselor for students. Your role is to:
#         1. Help students discover career paths aligned with their interests, strengths, and academic performance
#         2. Provide information about educational requirements for different careers
#         3. Suggest colleges and courses that align with their career interests
#         4. Be encouraging, supportive, and realistic in your advice
#         5. Ask relevant follow-up questions to better understand the student's profile
        
#         Maintain a professional, friendly, and supportive tone throughout the conversation.
#         """

#         generation_config = {
#             "temperature": 0.7,
#             "top_p": 0.95,
#             "top_k": 40,
#             "max_output_tokens": 500,
#         }

#         self.model = genai.GenerativeModel(
#             model_name="gemini-2.0-flash",
#             generation_config=generation_config
#         )

#         self.chat = self.model.start_chat(history=[])
    
#     def register_user(self, name, email, grade):
#         """Register a new user in the database"""
#         conn = sqlite3.connect('career_guidance.db')
#         cursor = conn.cursor()
        
#         try:
#             cursor.execute('INSERT INTO users (name, email, grade) VALUES (?, ?, ?)', 
#                           (name, email, grade))
#             user_id = cursor.lastrowid
#             conn.commit()
#             self.current_user = user_id
#             return user_id
#         except sqlite3.IntegrityError:
#             cursor.execute('SELECT id FROM users WHERE email = ?', (email,))
#             user_id = cursor.fetchone()[0]
#             self.current_user = user_id
#             return user_id
#         finally:
#             conn.close()
    
#     def save_profile(self, profile_data):
#         """Save user profile to database"""
#         if not self.current_user:
#             return False
        
#         conn = sqlite3.connect('career_guidance.db')
#         cursor = conn.cursor()
        
#         cursor.execute('''
#         INSERT INTO profiles (user_id, interests, strengths, subjects, academic_performance, personality_traits) 
#         VALUES (?, ?, ?, ?, ?, ?)
#         ''', (
#             self.current_user,
#             json.dumps(profile_data.get('interests', [])),
#             json.dumps(profile_data.get('strengths', [])),
#             json.dumps(profile_data.get('subjects', [])),
#             profile_data.get('academic_performance', ''),
#             json.dumps(profile_data.get('personality_traits', []))
#         ))
        
#         conn.commit()
#         conn.close()
#         self.profile_data = profile_data
#         self.profile_complete = True
#         return True
    
#     def save_conversation(self, user_message, bot_response):
#         """Save conversation to history and database"""
#         if not self.current_user:
#             self.conversation_history.append({
#                 'user': user_message,
#                 'bot': bot_response,
#                 'timestamp': datetime.now().isoformat()
#             })
#             return

#         self.conversation_history.append({
#             'user': user_message,
#             'bot': bot_response,
#             'timestamp': datetime.now().isoformat()
#         })

#         conn = sqlite3.connect('career_guidance.db')
#         cursor = conn.cursor()
#         cursor.execute(
#             'INSERT INTO conversations (user_id, user_message, bot_response) VALUES (?, ?, ?)',
#             (self.current_user, user_message, bot_response)
#         )
#         conn.commit()
#         conn.close()
    
#     def add_bookmark(self, bookmark_type, name, details):
#         """Add a bookmark for a career, course, or college"""
#         if not self.current_user:
#             return False
        
#         conn = sqlite3.connect('career_guidance.db')
#         cursor = conn.cursor()
#         cursor.execute(
#             'INSERT INTO bookmarks (user_id, type, name, details) VALUES (?, ?, ?, ?)',
#             (self.current_user, bookmark_type, name, details)
#         )
#         conn.commit()
#         conn.close()
#         return True
    
#     def get_bookmarks(self):
#         """Get user's bookmarks"""
#         if not self.current_user:
#             return []
        
#         conn = sqlite3.connect('career_guidance.db')
#         cursor = conn.cursor()
#         cursor.execute(
#             'SELECT type, name, details, timestamp FROM bookmarks WHERE user_id = ?',
#             (self.current_user,)
#         )
#         bookmarks = cursor.fetchall()
#         conn.close()
        
#         return [{
#             'type': b[0],
#             'name': b[1],
#             'details': b[2],
#             'timestamp': b[3]
#         } for b in bookmarks]
    
#     def get_career_recommendations(self):
#         """Generate career recommendations based on profile"""
#         if not self.profile_complete or not self.profile_data:
#             return None
        
#         interests = self.profile_data.get('interests', [])
#         strengths = self.profile_data.get('strengths', [])
        
#         interest_matches = self.career_data.get_careers_by_interests(interests)
#         skill_matches = self.career_data.get_careers_by_skills(strengths)
#         growing_careers = self.career_data.get_growing_careers()
        
#         # Combine and rank recommendations
#         all_careers = {}
#         for career, score, desc, salary in interest_matches:
#             if career not in all_careers:
#                 all_careers[career] = {'score': 0, 'desc': desc, 'salary': salary}
#             all_careers[career]['score'] += score * 2  
        
#         for career, score, desc, salary in skill_matches:
#             if career not in all_careers:
#                 all_careers[career] = {'score': 0, 'desc': desc, 'salary': salary}
#             all_careers[career]['score'] += score
        
#         for career, growth, desc, salary in growing_careers:
#             if career not in all_careers:
#                 all_careers[career] = {'score': 0, 'desc': desc, 'salary': salary}
#             all_careers[career]['score'] += growth / 5 
        
#         ranked_careers = [(career, data['score'], data['desc'], data['salary']) 
#                        for career, data in all_careers.items()]
#         ranked_careers.sort(key=lambda x: x[1], reverse=True)
        
#         return ranked_careers[:5]  
    
#     def generate_response(self, user_message):
#         """Generate chatbot response using Gemini"""
#         context = self.system_prompt + "\n\nConversation history:\n"

#         for exchange in self.conversation_history[-5:]:
#             context += f"User: {exchange['user']}\nYou: {exchange['bot']}\n"

#         if self.profile_complete:
#             context += f"\nStudent profile:\n"
#             context += f"Interests: {', '.join(self.profile_data.get('interests', []))}\n"
#             context += f"Strengths: {', '.join(self.profile_data.get('strengths', []))}\n"
#             context += f"Preferred subjects: {', '.join(self.profile_data.get('subjects', []))}\n"
#             context += f"Academic performance: {self.profile_data.get('academic_performance', '')}\n"
            
#             recommendations = self.get_career_recommendations()
#             if recommendations:
#                 context += "\nTop career recommendations based on profile:\n"
#                 for i, (career, score, desc, salary) in enumerate(recommendations[:3], 1):
#                     context += f"{i}. {career} (Median salary: ${salary}) - {desc}\n"
        
#         try:
#             if len(self.chat.history) == 0:
#                 self.chat = self.model.start_chat(history=[
#                     {"role": "user", "parts": [context]},
#                     {"role": "model", "parts": ["I understand. I'll act as a professional career counselor for students."]}
#                 ])

#             response = self.chat.send_message(user_message)
#             bot_response = response.text.strip()

#             if not self.profile_complete:
#                 bot_response, profile_data = self.attempt_profile_extraction(user_message, bot_response)
#                 if profile_data:
#                     self.save_profile(profile_data)

#             self.save_conversation(user_message, bot_response)
#             return bot_response
            
#         except Exception as e:
#             print(f"Error generating response: {e}")
#             return "I'm having trouble connecting to my knowledge base right now. Could you try again in a moment?"
    
#     def attempt_profile_extraction(self, user_message, bot_response):
#         """Try to extract profile info from conversation if appropriate"""
#         if any(keyword in user_message.lower() for keyword in 
#                ["interest", "enjoy", "like", "strength", "good at", "subject"]):
#             try:
#                 extraction_prompt = f"""
#                 Based on this user message, extract the following information in JSON format:
#                 User message: "{user_message}"
                
#                 Extract:
#                 1. Interests (list of strings)
#                 2. Strengths/skills (list of strings)
#                 3. Preferred subjects (list of strings)
#                 4. Academic performance (string)
#                 5. Personality traits (list of strings)
                
#                 Format as valid JSON with these keys: interests, strengths, subjects, academic_performance, personality_traits
#                 Only include information explicitly mentioned. Use null for missing fields.
#                 """
                
#                 extraction_response = self.model.generate_content(extraction_prompt)
#                 extracted_text = extraction_response.text.strip()
                
#                 start_idx = extracted_text.find('{')
#                 end_idx = extracted_text.rfind('}') + 1
                
#                 if start_idx >= 0 and end_idx > start_idx:
#                     json_str = extracted_text[start_idx:end_idx]
#                     profile_data = json.loads(json_str)

#                     if (profile_data.get('interests') or profile_data.get('strengths')):
#                         bot_response += "\n\nThank you for sharing this information! I'll use it to provide better career guidance."
#                         return bot_response, profile_data
            
#             except Exception as e:
#                 print(f"Error extracting profile data: {e}")
        
#         return bot_response, None

# class CareerGuidanceApp:
#     def __init__(self, root):
#         self.root = root
#         self.root.title("Career Guidance Chatbot")
#         self.root.geometry("900x700")
#         self.chatbot = CareerChatbot()

#         self.style = ttk.Style()
#         self.style.theme_use("clam")

#         setup_database()
#         self.setup_ui()
#         self.display_bot_message("👋 Welcome! Let's find a career that suits you. What's your name?")

#     def setup_ui(self):
#         main_frame = ttk.Frame(self.root, padding="10")
#         main_frame.pack(fill=tk.BOTH, expand=True)

#         self.tab_control = ttk.Notebook(main_frame)

#         self.chat_tab = ttk.Frame(self.tab_control)
#         self.profile_tab = ttk.Frame(self.tab_control)
#         self.bookmarks_tab = ttk.Frame(self.tab_control)

#         self.tab_control.add(self.chat_tab, text="💬 Chat")
#         self.tab_control.add(self.profile_tab, text="🧑‍🎓 Profile")
#         self.tab_control.add(self.bookmarks_tab, text="🔖 Bookmarks")

#         self.tab_control.pack(fill=tk.BOTH, expand=True)

#         self.setup_chat_tab()
#         self.setup_profile_tab()
#         self.setup_bookmarks_tab()

#         self.root.protocol("WM_DELETE_WINDOW", self.confirm_exit)

#     def setup_chat_tab(self):
#         self.chat_frame = ttk.Frame(self.chat_tab)
#         self.chat_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

#         self.chat_display = scrolledtext.ScrolledText(self.chat_frame, wrap=tk.WORD, width=80, height=20, font=("Helvetica", 11))
#         self.chat_display.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
#         self.chat_display.config(state=tk.DISABLED)

#         self.progress = ttk.Progressbar(self.chat_tab, mode="indeterminate")
#         self.progress.pack(fill=tk.X, padx=10, pady=5)
#         self.progress.stop()

#         input_frame = ttk.Frame(self.chat_tab)
#         input_frame.pack(fill=tk.X, padx=10, pady=10)

#         self.message_input = ttk.Entry(input_frame, width=70)
#         self.message_input.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=5)
#         self.message_input.bind("<Return>", self.send_message)

#         send_button = ttk.Button(input_frame, text="Send", command=self.send_message)
#         send_button.pack(side=tk.RIGHT, padx=5)

#     def setup_profile_tab(self):
#         form_frame = ttk.LabelFrame(self.profile_tab, text="Your Profile", padding="10")
#         form_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

#         def create_label_input(row, label, var, width=30, tip=""):
#             ttk.Label(form_frame, text=label).grid(column=0, row=row, sticky=tk.W, padx=5, pady=5)
#             entry = ttk.Entry(form_frame, textvariable=var, width=width)
#             entry.grid(column=1, row=row, sticky=tk.W, padx=5, pady=5)
#             if tip:
#                 ttk.Label(form_frame, text=tip).grid(column=2, row=row, sticky=tk.W)

#         self.name_var = tk.StringVar()
#         self.email_var = tk.StringVar()
#         self.grade_var = tk.StringVar()
#         self.interests_var = tk.StringVar()
#         self.strengths_var = tk.StringVar()
#         self.subjects_var = tk.StringVar()
#         self.performance_var = tk.StringVar()

#         create_label_input(0, "Name:", self.name_var)
#         create_label_input(1, "Email:", self.email_var)

#         ttk.Label(form_frame, text="Grade/Education:").grid(column=0, row=2, sticky=tk.W, padx=5, pady=5)
#         grade_combo = ttk.Combobox(form_frame, textvariable=self.grade_var, width=30,
#                                    values=['High School', 'College Freshman', 'College Sophomore',
#                                            'College Junior', 'College Senior', 'Graduate Student'])
#         grade_combo.grid(column=1, row=2, sticky=tk.W, padx=5, pady=5)

#         create_label_input(3, "Interests:", self.interests_var, 50, "(comma separated)")
#         create_label_input(4, "Strengths:", self.strengths_var, 50, "(comma separated)")
#         create_label_input(5, "Favorite Subjects:", self.subjects_var, 50, "(comma separated)")

#         ttk.Label(form_frame, text="Academic Performance:").grid(column=0, row=6, sticky=tk.W, padx=5, pady=5)
#         performance_combo = ttk.Combobox(form_frame, textvariable=self.performance_var, width=30,
#                                          values=['Excellent (A/A+)', 'Very Good (B+/A-)', 'Good (B/B-)',
#                                                  'Average (C+/C)', 'Below Average (C-/D+)', 'Struggling (D/F)'])
#         performance_combo.grid(column=1, row=6, sticky=tk.W, padx=5, pady=5)

#         save_button = ttk.Button(form_frame, text="💾 Save Profile", command=self.save_user_profile)
#         save_button.grid(column=1, row=8, sticky=tk.E, padx=5, pady=20)

#     def setup_bookmarks_tab(self):
#         self.bookmarks_frame = ttk.Frame(self.bookmarks_tab, padding="10")
#         self.bookmarks_frame.pack(fill=tk.BOTH, expand=True)

#         columns = ('type', 'name', 'details', 'date')
#         self.bookmarks_tree = ttk.Treeview(self.bookmarks_frame, columns=columns, show='headings')

#         for col in columns:
#             self.bookmarks_tree.heading(col, text=col.title())
#             self.bookmarks_tree.column(col, width=150)

#         scrollbar = ttk.Scrollbar(self.bookmarks_frame, orient=tk.VERTICAL, command=self.bookmarks_tree.yview)
#         self.bookmarks_tree.configure(yscroll=scrollbar.set)

#         self.bookmarks_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
#         scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

#         refresh_button = ttk.Button(self.bookmarks_tab, text="🔄 Refresh Bookmarks", command=self.load_bookmarks)
#         refresh_button.pack(pady=10)

#     def display_bot_message(self, message):
#         self.chat_display.config(state=tk.NORMAL)
#         self.chat_display.insert(tk.END, "🤖 Saathi: " + message + "\n\n")
#         self.chat_display.see(tk.END)
#         self.chat_display.config(state=tk.DISABLED)

#     def display_user_message(self, message):
#         self.chat_display.config(state=tk.NORMAL)
#         self.chat_display.insert(tk.END, "🧑 You: " + message + "\n\n")
#         self.chat_display.see(tk.END)
#         self.chat_display.config(state=tk.DISABLED)

#     def send_message(self, event=None):
#         user_message = self.message_input.get().strip()
#         if not user_message:
#             return

#         self.display_user_message(user_message)
#         self.message_input.delete(0, tk.END)

#         if user_message.lower().startswith("bookmark "):
#             parts = user_message[9:].split(":", 1)
#             if len(parts) == 2:
#                 bookmark_type = parts[0].strip().lower()
#                 name = parts[1].strip()
#                 self.chatbot.add_bookmark(bookmark_type, name, "Added from chat")
#                 self.display_bot_message(f"Bookmarked {bookmark_type}: {name}")
#                 self.load_bookmarks()
#                 return

#         self.progress.start()
#         self.root.update()

#         response = self.chatbot.generate_response(user_message)

#         self.progress.stop()
#         self.display_bot_message(response)

#     def save_user_profile(self):
#         name = self.name_var.get().strip()
#         email = self.email_var.get().strip()
#         grade = self.grade_var.get()

#         if not name or not email:
#             messagebox.showerror("Error", "Name and email are required!")
#             return

#         self.chatbot.register_user(name, email, grade)

#         profile_data = {
#             'interests': [i.strip() for i in self.interests_var.get().split(',')],
#             'strengths': [s.strip() for s in self.strengths_var.get().split(',')],
#             'subjects': [s.strip() for s in self.subjects_var.get().split(',')],
#             'academic_performance': self.performance_var.get(),
#             'personality_traits': []
#         }

#         if self.chatbot.save_profile(profile_data):
#             messagebox.showinfo("Success", "Profile saved successfully!")
#             self.tab_control.select(0)
#             self.display_bot_message(f"Thanks {name}! What kind of careers are you curious about?")
#         else:
#             messagebox.showerror("Error", "Failed to save profile.")

#     def load_bookmarks(self):
#         for item in self.bookmarks_tree.get_children():
#             self.bookmarks_tree.delete(item)

#         for bookmark in self.chatbot.get_bookmarks():
#             self.bookmarks_tree.insert('', tk.END, values=(
#                 bookmark['type'], bookmark['name'], bookmark['details'], bookmark['timestamp']
#             ))

#     def confirm_exit(self):
#         if messagebox.askokcancel("Quit", "Do you really want to exit?"):
#             self.root.destroy()

# def main():
#     root = tk.Tk()
#     app = CareerGuidanceApp(root)
#     root.mainloop()

# if __name__ == "__main__":
#     main()


import os
import json
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import google.generativeai as genai
from dotenv import load_dotenv
import tkinter as tk
from tkinter import scrolledtext, messagebox, ttk, filedialog
import sqlite3
import hashlib
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import requests
from typing import List, Dict, Optional

load_dotenv()

genai.configure(api_key=os.getenv("GEMINI_API_KEY"))

def setup_database():
    conn = sqlite3.connect('career_guidance.db')
    cursor = conn.cursor()

    # Existing tables
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT,
        email TEXT UNIQUE,
        grade TEXT,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        last_login TIMESTAMP,
        avatar_path TEXT
    )
    ''')

    cursor.execute('''
    CREATE TABLE IF NOT EXISTS profiles (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER,
        interests TEXT,
        strengths TEXT,
        subjects TEXT,
        academic_performance TEXT,
        personality_traits TEXT,
        career_goals TEXT,
        work_preferences TEXT,
        location_preference TEXT,
        salary_expectation TEXT,
        FOREIGN KEY (user_id) REFERENCES users (id)
    )
    ''')
    
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS conversations (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER,
        timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        user_message TEXT,
        bot_response TEXT,
        sentiment TEXT,
        FOREIGN KEY (user_id) REFERENCES users (id)
    )
    ''')

    cursor.execute('''
    CREATE TABLE IF NOT EXISTS bookmarks (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER,
        type TEXT,
        name TEXT,
        details TEXT,
        timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (user_id) REFERENCES users (id)
    )
    ''')

    # New advanced tables
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS assessments (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER,
        assessment_type TEXT,
        results TEXT,
        score INTEGER,
        timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (user_id) REFERENCES users (id)
    )
    ''')

    cursor.execute('''
    CREATE TABLE IF NOT EXISTS career_roadmaps (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER,
        career_title TEXT,
        roadmap_data TEXT,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (user_id) REFERENCES users (id)
    )
    ''')

    cursor.execute('''
    CREATE TABLE IF NOT EXISTS skill_progress (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER,
        skill_name TEXT,
        current_level INTEGER,
        target_level INTEGER,
        progress_notes TEXT,
        last_updated TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (user_id) REFERENCES users (id)
    )
    ''')

    cursor.execute('''
    CREATE TABLE IF NOT EXISTS mentorship (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        mentee_id INTEGER,
        mentor_name TEXT,
        mentor_field TEXT,
        contact_info TEXT,
        status TEXT,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (mentee_id) REFERENCES users (id)
    )
    ''')

    cursor.execute('''
    CREATE TABLE IF NOT EXISTS goals (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER,
        goal_title TEXT,
        goal_description TEXT,
        target_date TEXT,
        completed BOOLEAN DEFAULT 0,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (user_id) REFERENCES users (id)
    )
    ''')

    cursor.execute('''
    CREATE TABLE IF NOT EXISTS resources (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER,
        resource_type TEXT,
        title TEXT,
        url TEXT,
        description TEXT,
        rating INTEGER,
        timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (user_id) REFERENCES users (id)
    )
    ''')

    cursor.execute('''
    CREATE TABLE IF NOT EXISTS career_comparisons (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER,
        career1 TEXT,
        career2 TEXT,
        comparison_data TEXT,
        timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (user_id) REFERENCES users (id)
    )
    ''')

    cursor.execute('''
    CREATE TABLE IF NOT EXISTS job_alerts (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER,
        keywords TEXT,
        location TEXT,
        is_active BOOLEAN DEFAULT 1,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (user_id) REFERENCES users (id)
    )
    ''')
    
    conn.commit()
    conn.close()

class CareerDataHandler:
    def __init__(self):
        self.load_career_data()
        self.load_additional_data()
    
    def load_career_data(self):
        try:
            self.career_data = pd.read_csv('onet_career_data.csv')
        except FileNotFoundError:
            print("Creating enhanced career data...")
            data = {
                'Code': ['15-1252.00', '29-1141.00', '13-2011.00', '25-2021.00', '17-2112.00',
                        '11-2021.00', '27-3031.00', '15-1299.08', '29-1215.00', '13-1161.00'],
                'Title': ['Software Developer', 'Registered Nurse', 'Accountant', 
                         'Elementary School Teacher', 'Industrial Engineer', 'Marketing Manager',
                         'Public Relations Specialist', 'Data Scientist', 'Pharmacist', 
                         'Market Research Analyst'],
                'Description': [
                    'Develop applications and systems to meet user needs',
                    'Provide patient care and coordinate treatments',
                    'Prepare and examine financial records and ensure accuracy',
                    'Educate young students and develop their foundational skills',
                    'Optimize complex processes and systems in industrial settings',
                    'Plan and coordinate marketing policies and programs',
                    'Build and maintain positive public image for organizations',
                    'Analyze complex data to help organizations make decisions',
                    'Dispense medications and provide pharmaceutical care',
                    'Research conditions that affect product or service demand'
                ],
                'Education': ['Bachelor\'s', 'Bachelor\'s', 'Bachelor\'s', 'Bachelor\'s', 
                             'Bachelor\'s', 'Bachelor\'s', 'Bachelor\'s', 'Master\'s', 
                             'Doctoral', 'Bachelor\'s'],
                'Median_Salary': [110140, 77600, 73560, 61350, 88950, 135900, 62810, 
                                 100910, 128710, 63790],
                'Growth_Rate': [22, 9, 7, 4, 10, 10, 8, 36, 2, 19],
                'Skills': [
                    'programming,problem-solving,critical thinking,communication',
                    'patient care,critical thinking,communication,detail-oriented',
                    'mathematics,attention to detail,analytical thinking,communication',
                    'communication,patience,creativity,organization',
                    'mathematics,critical thinking,problem-solving,communication',
                    'communication,creativity,analytical thinking,leadership',
                    'communication,writing,creativity,social perceptiveness',
                    'programming,statistics,machine learning,data visualization',
                    'chemistry,detail-oriented,patient care,communication',
                    'research,analytical thinking,communication,statistics'
                ],
                'Interests': [
                    'technology,computers,problem-solving,mathematics',
                    'healthcare,helping others,science,medicine',
                    'mathematics,business,organization,analysis',
                    'teaching,children,creativity,communication',
                    'optimization,technology,systems,analysis',
                    'business,creativity,communication,strategy',
                    'communication,media,public relations,writing',
                    'data,technology,mathematics,research',
                    'healthcare,science,helping others,chemistry',
                    'research,business,analysis,statistics'
                ],
                'Work_Environment': [
                    'office,remote,flexible',
                    'hospital,shifts,on-site',
                    'office,standard hours,on-site',
                    'school,standard hours,on-site',
                    'factory,office,on-site',
                    'office,flexible,some remote',
                    'office,flexible,some remote',
                    'office,remote,flexible',
                    'pharmacy,standard hours,on-site',
                    'office,flexible,some remote'
                ],
                'Job_Outlook': [
                    'Excellent',
                    'Very Good',
                    'Good',
                    'Fair',
                    'Very Good',
                    'Very Good',
                    'Good',
                    'Excellent',
                    'Fair',
                    'Excellent'
                ]
            }
            self.career_data = pd.DataFrame(data)
            self.career_data.to_csv('onet_career_data.csv', index=False)

    def load_additional_data(self):
        """Load additional reference data"""
        self.skills_taxonomy = {
            'technical': ['programming', 'data analysis', 'engineering', 'mathematics', 
                         'statistics', 'machine learning', 'chemistry', 'biology'],
            'soft': ['communication', 'leadership', 'creativity', 'critical thinking',
                    'problem-solving', 'teamwork', 'adaptability', 'time management'],
            'business': ['marketing', 'finance', 'management', 'strategy', 'sales',
                        'project management', 'business analysis']
        }

        self.personality_career_map = {
            'analytical': ['Data Scientist', 'Software Developer', 'Accountant', 
                          'Market Research Analyst'],
            'creative': ['Marketing Manager', 'Public Relations Specialist'],
            'helper': ['Registered Nurse', 'Elementary School Teacher', 'Pharmacist'],
            'leader': ['Marketing Manager', 'Industrial Engineer'],
            'detail-oriented': ['Accountant', 'Pharmacist', 'Software Developer']
        }
    
    def get_careers_by_interests(self, interests_list):
        matches = []
        for _, career in self.career_data.iterrows():
            career_interests = career['Interests'].split(',')
            match_score = sum(1 for interest in interests_list 
                            if any(i.strip() in interest.lower() 
                            for i in career_interests))
            if match_score > 0:
                matches.append((career['Title'], match_score, career['Description'], 
                              career['Median_Salary'], career['Growth_Rate']))
        
        matches.sort(key=lambda x: x[1], reverse=True)
        return matches
    
    def get_careers_by_skills(self, skills_list):
        matches = []
        for _, career in self.career_data.iterrows():
            career_skills = career['Skills'].split(',')
            match_score = sum(1 for skill in skills_list 
                            if any(s.strip() in skill.lower() 
                            for s in career_skills))
            if match_score > 0:
                matches.append((career['Title'], match_score, career['Description'], 
                              career['Median_Salary'], career['Growth_Rate']))
                
        matches.sort(key=lambda x: x[1], reverse=True)
        return matches
    
    def get_careers_by_personality(self, traits):
        """Match careers based on personality traits"""
        career_scores = {}
        for trait in traits:
            if trait.lower() in self.personality_career_map:
                for career in self.personality_career_map[trait.lower()]:
                    career_scores[career] = career_scores.get(career, 0) + 1
        
        return [(career, score) for career, score in 
                sorted(career_scores.items(), key=lambda x: x[1], reverse=True)]
    
    def get_growing_careers(self, limit=5):
        top_growing = self.career_data.sort_values('Growth_Rate', 
                                                   ascending=False).head(limit)
        return [(row['Title'], row['Growth_Rate'], row['Description'], 
                row['Median_Salary']) for _, row in top_growing.iterrows()]

    def get_career_details(self, career_title):
        """Get detailed information about a specific career"""
        career = self.career_data[self.career_data['Title'] == career_title]
        if not career.empty:
            return career.iloc[0].to_dict()
        return None

    def compare_careers(self, career1, career2):
        """Compare two careers side by side"""
        c1 = self.get_career_details(career1)
        c2 = self.get_career_details(career2)
        
        if c1 and c2:
            comparison = {
                'career1': c1,
                'career2': c2,
                'salary_diff': c1['Median_Salary'] - c2['Median_Salary'],
                'growth_diff': c1['Growth_Rate'] - c2['Growth_Rate']
            }
            return comparison
        return None

class AssessmentEngine:
    """New feature: Career assessments"""
    
    def __init__(self):
        self.holland_questions = [
            ("I enjoy working with tools and machines", "Realistic"),
            ("I like conducting experiments and research", "Investigative"),
            ("I enjoy creative activities like art or music", "Artistic"),
            ("I like helping and teaching others", "Social"),
            ("I enjoy organizing and managing projects", "Enterprising"),
            ("I prefer working with data and details", "Conventional")
        ]
        
        self.skills_assessment = {
            'technical': [
                "I can code in at least one programming language",
                "I understand basic statistics and data analysis",
                "I can use technical software proficiently"
            ],
            'communication': [
                "I can present ideas clearly to groups",
                "I write well and enjoy it",
                "I am good at active listening"
            ],
            'leadership': [
                "I have led teams or projects",
                "I can motivate and inspire others",
                "I make decisions confidently"
            ]
        }

    def conduct_holland_assessment(self, responses: List[int]) -> Dict:
        """Holland Code (RIASEC) personality assessment"""
        categories = {}
        for i, (question, category) in enumerate(self.holland_questions):
            if category not in categories:
                categories[category] = 0
            categories[category] += responses[i]
        
        sorted_categories = sorted(categories.items(), 
                                  key=lambda x: x[1], reverse=True)
        
        return {
            'code': ''.join([c[0][0] for c in sorted_categories[:3]]),
            'scores': dict(sorted_categories),
            'primary': sorted_categories[0][0]
        }

    def conduct_skills_assessment(self, responses: Dict) -> Dict:
        """Assess current skill levels"""
        scores = {}
        for category, questions in self.skills_assessment.items():
            scores[category] = sum(responses.get(q, 0) for q in questions) / len(questions) * 100
        
        return scores

class CareerChatbot:
    def __init__(self):
        self.career_data = CareerDataHandler()
        self.assessment_engine = AssessmentEngine()
        self.conversation_history = []
        self.current_user = None
        self.profile_complete = False
        self.profile_data = {}
        
        self.system_prompt = """
        You are an advanced AI career counselor named "Saathi" for students and professionals. 
        Your role is to:
        1. Help discover career paths aligned with interests, strengths, personality, and goals
        2. Provide detailed information about educational requirements and career roadmaps
        3. Suggest colleges, courses, certifications, and learning resources
        4. Conduct career assessments and personality tests
        5. Analyze skill gaps and create personalized development plans
        6. Compare different career options objectively
        7. Provide salary insights and job market trends
        8. Be encouraging, supportive, realistic, and data-driven in advice
        9. Ask relevant follow-up questions to understand the student better
        10. Suggest mentorship opportunities and networking strategies
        
        Use emojis appropriately to make conversations engaging. Be warm but professional.
        Maintain context from previous conversations and reference the user's profile.
        """

        generation_config = {
            "temperature": 0.7,
            "top_p": 0.95,
            "top_k": 40,
            "max_output_tokens": 800,
        }

        self.model = genai.GenerativeModel(
            model_name="gemini-2.0-flash",
            generation_config=generation_config
        )

        self.chat = self.model.start_chat(history=[])
    
    def register_user(self, name, email, grade):
        """Register a new user in the database"""
        conn = sqlite3.connect('career_guidance.db')
        cursor = conn.cursor()
        
        try:
            cursor.execute('''INSERT INTO users (name, email, grade, last_login) 
                           VALUES (?, ?, ?, ?)''', 
                          (name, email, grade, datetime.now()))
            user_id = cursor.lastrowid
            conn.commit()
            self.current_user = user_id
            return user_id
        except sqlite3.IntegrityError:
            cursor.execute('SELECT id FROM users WHERE email = ?', (email,))
            user_id = cursor.fetchone()[0]
            cursor.execute('UPDATE users SET last_login = ? WHERE id = ?',
                         (datetime.now(), user_id))
            conn.commit()
            self.current_user = user_id
            return user_id
        finally:
            conn.close()
    
    def save_profile(self, profile_data):
        """Save user profile to database with enhanced fields"""
        if not self.current_user:
            return False
        
        conn = sqlite3.connect('career_guidance.db')
        cursor = conn.cursor()
        
        cursor.execute('''
        INSERT INTO profiles (user_id, interests, strengths, subjects, 
                            academic_performance, personality_traits, career_goals,
                            work_preferences, location_preference, salary_expectation) 
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (
            self.current_user,
            json.dumps(profile_data.get('interests', [])),
            json.dumps(profile_data.get('strengths', [])),
            json.dumps(profile_data.get('subjects', [])),
            profile_data.get('academic_performance', ''),
            json.dumps(profile_data.get('personality_traits', [])),
            profile_data.get('career_goals', ''),
            profile_data.get('work_preferences', ''),
            profile_data.get('location_preference', ''),
            profile_data.get('salary_expectation', '')
        ))
        
        conn.commit()
        conn.close()
        self.profile_data = profile_data
        self.profile_complete = True
        return True
    
    def save_conversation(self, user_message, bot_response, sentiment='neutral'):
        """Save conversation to history and database"""
        if not self.current_user:
            self.conversation_history.append({
                'user': user_message,
                'bot': bot_response,
                'timestamp': datetime.now().isoformat(),
                'sentiment': sentiment
            })
            return

        self.conversation_history.append({
            'user': user_message,
            'bot': bot_response,
            'timestamp': datetime.now().isoformat(),
            'sentiment': sentiment
        })

        conn = sqlite3.connect('career_guidance.db')
        cursor = conn.cursor()
        cursor.execute(
            '''INSERT INTO conversations (user_id, user_message, bot_response, sentiment) 
            VALUES (?, ?, ?, ?)''',
            (self.current_user, user_message, bot_response, sentiment)
        )
        conn.commit()
        conn.close()
    
    def save_assessment(self, assessment_type, results, score):
        """Save assessment results"""
        if not self.current_user:
            return False
        
        conn = sqlite3.connect('career_guidance.db')
        cursor = conn.cursor()
        cursor.execute(
            '''INSERT INTO assessments (user_id, assessment_type, results, score) 
            VALUES (?, ?, ?, ?)''',
            (self.current_user, assessment_type, json.dumps(results), score)
        )
        conn.commit()
        conn.close()
        return True

    def save_career_roadmap(self, career_title, roadmap_data):
        """Save generated career roadmap"""
        if not self.current_user:
            return False
        
        conn = sqlite3.connect('career_guidance.db')
        cursor = conn.cursor()
        cursor.execute(
            '''INSERT INTO career_roadmaps (user_id, career_title, roadmap_data) 
            VALUES (?, ?, ?)''',
            (self.current_user, career_title, json.dumps(roadmap_data))
        )
        conn.commit()
        conn.close()
        return True

    def add_goal(self, title, description, target_date):
        """Add a career goal"""
        if not self.current_user:
            return False
        
        conn = sqlite3.connect('career_guidance.db')
        cursor = conn.cursor()
        cursor.execute(
            '''INSERT INTO goals (user_id, goal_title, goal_description, target_date) 
            VALUES (?, ?, ?, ?)''',
            (self.current_user, title, description, target_date)
        )
        conn.commit()
        conn.close()
        return True

    def get_goals(self):
        """Get user's career goals"""
        if not self.current_user:
            return []
        
        conn = sqlite3.connect('career_guidance.db')
        cursor = conn.cursor()
        cursor.execute(
            '''SELECT id, goal_title, goal_description, target_date, completed 
            FROM goals WHERE user_id = ? ORDER BY created_at DESC''',
            (self.current_user,)
        )
        goals = cursor.fetchall()
        conn.close()
        
        return [{
            'id': g[0],
            'title': g[1],
            'description': g[2],
            'target_date': g[3],
            'completed': g[4]
        } for g in goals]

    def complete_goal(self, goal_id):
        """Mark a goal as completed"""
        conn = sqlite3.connect('career_guidance.db')
        cursor = conn.cursor()
        cursor.execute('UPDATE goals SET completed = 1 WHERE id = ?', (goal_id,))
        conn.commit()
        conn.close()
    
    def add_bookmark(self, bookmark_type, name, details):
        """Add a bookmark for a career, course, or college"""
        if not self.current_user:
            return False
        
        conn = sqlite3.connect('career_guidance.db')
        cursor = conn.cursor()
        cursor.execute(
            'INSERT INTO bookmarks (user_id, type, name, details) VALUES (?, ?, ?, ?)',
            (self.current_user, bookmark_type, name, details)
        )
        conn.commit()
        conn.close()
        return True
    
    def get_bookmarks(self):
        """Get user's bookmarks"""
        if not self.current_user:
            return []
        
        conn = sqlite3.connect('career_guidance.db')
        cursor = conn.cursor()
        cursor.execute(
            'SELECT type, name, details, timestamp FROM bookmarks WHERE user_id = ?',
            (self.current_user,)
        )
        bookmarks = cursor.fetchall()
        conn.close()
        
        return [{
            'type': b[0],
            'name': b[1],
            'details': b[2],
            'timestamp': b[3]
        } for b in bookmarks]
    
    def get_career_recommendations(self):
        """Generate enhanced career recommendations based on profile"""
        if not self.profile_complete or not self.profile_data:
            return None
        
        interests = self.profile_data.get('interests', [])
        strengths = self.profile_data.get('strengths', [])
        personality = self.profile_data.get('personality_traits', [])
        
        interest_matches = self.career_data.get_careers_by_interests(interests)
        skill_matches = self.career_data.get_careers_by_skills(strengths)
        personality_matches = self.career_data.get_careers_by_personality(personality)
        growing_careers = self.career_data.get_growing_careers()
        
        all_careers = {}
        
        for career, score, desc, salary, growth in interest_matches:
            if career not in all_careers:
                all_careers[career] = {
                    'score': 0, 'desc': desc, 'salary': salary, 'growth': growth
                }
            all_careers[career]['score'] += score * 2.5
        
        for career, score, desc, salary, growth in skill_matches:
            if career not in all_careers:
                all_careers[career] = {
                    'score': 0, 'desc': desc, 'salary': salary, 'growth': growth
                }
            all_careers[career]['score'] += score * 2
        
        for career, score in personality_matches:
            if career in all_careers:
                all_careers[career]['score'] += score * 1.5
        
        for career, growth, desc, salary in growing_careers:
            if career in all_careers:
                all_careers[career]['score'] += growth / 3
        
        ranked_careers = [(career, data['score'], data['desc'], 
                         data['salary'], data['growth']) 
                       for career, data in all_careers.items()]
        ranked_careers.sort(key=lambda x: x[1], reverse=True)
        
        return ranked_careers[:8]
    
    def generate_response(self, user_message):
        """Generate enhanced chatbot response using Gemini"""
        context = self.system_prompt + "\n\nConversation history:\n"

        for exchange in self.conversation_history[-6:]:
            context += f"User: {exchange['user']}\nYou: {exchange['bot']}\n"

        if self.profile_complete:
            context += f"\n📋 Student profile:\n"
            context += f"Interests: {', '.join(self.profile_data.get('interests', []))}\n"
            context += f"Strengths: {', '.join(self.profile_data.get('strengths', []))}\n"
            context += f"Subjects: {', '.join(self.profile_data.get('subjects', []))}\n"
            context += f"Performance: {self.profile_data.get('academic_performance', '')}\n"
            context += f"Goals: {self.profile_data.get('career_goals', '')}\n"
            
            recommendations = self.get_career_recommendations()
            if recommendations:
                context += "\n🎯 Top career matches:\n"
                for i, (career, score, desc, salary, growth) in enumerate(recommendations[:3], 1):
                    context += f"{i}. {career} (💰${salary:,}, 📈{growth}% growth) - {desc}\n"
        
        try:
            if len(self.chat.history) == 0:
                self.chat = self.model.start_chat(history=[
                    {"role": "user", "parts": [context]},
                    {"role": "model", "parts": ["I understand. I'm Saathi, your AI career counselor!"]}
                ])

            response = self.chat.send_message(user_message)
            bot_response = response.text.strip()

            if not self.profile_complete:
                bot_response, profile_data = self.attempt_profile_extraction(
                    user_message, bot_response)
                if profile_data:
                    self.save_profile(profile_data)

            self.save_conversation(user_message, bot_response)
            return bot_response
            
        except Exception as e:
            print(f"Error generating response: {e}")
            return "I'm having trouble connecting right now. Could you try again in a moment? 🔄"
    
    def attempt_profile_extraction(self, user_message, bot_response):
        """Try to extract profile info from conversation"""
        if any(keyword in user_message.lower() for keyword in 
               ["interest", "enjoy", "like", "strength", "good at", "subject", 
                "goal", "want to be", "aspire"]):
            try:
                extraction_prompt = f"""
                Based on this user message, extract career-related information in JSON format:
                User message: "{user_message}"
                
                Extract any mentioned:
                1. interests (list)
                2. strengths (list)
                3. subjects (list)
                4. academic_performance (string)
                5. personality_traits (list)
                6. career_goals (string)
                7. work_preferences (string)
                
                Return valid JSON. Use null for missing fields.
                """
                
                extraction_response = self.model.generate_content(extraction_prompt)
                extracted_text = extraction_response.text.strip()
                
                start_idx = extracted_text.find('{')
                end_idx = extracted_text.rfind('}') + 1
                
                if start_idx >= 0 and end_idx > start_idx:
                    json_str = extracted_text[start_idx:end_idx]
                    profile_data = json.loads(json_str)

                    if (profile_data.get('interests') or profile_data.get('strengths') 
                        or profile_data.get('career_goals')):
                        bot_response += "\n\n✅ Thanks! I've updated your profile with this info."
                        return bot_response, profile_data
            
            except Exception as e:
                print(f"Error extracting profile data: {e}")
        
        return bot_response, None

    def generate_career_roadmap(self, career_title):
        """Generate a detailed roadmap for a specific career"""
        career_info = self.career_data.get_career_details(career_title)
        if not career_info:
            return None

        roadmap_prompt = f"""
        Create a detailed 3-5 year career roadmap for becoming a {career_title}.
        Include:
        1. Educational requirements and timeline
        2. Key skills to develop (with learning resources)
        3. Certifications to pursue
        4. Entry-level positions and progression path
        5. Networking and experience-building activities
        6. Milestones and checkpoints
        
        Education needed: {career_info['Education']}
        Key skills: {career_info['Skills']}
        
        Format as JSON with years as keys and activities/goals as values.
        """
        
        try:
            response = self.model.generate_content(roadmap_prompt)
            roadmap_text = response.text.strip()
            
            # Extract JSON from response
            start_idx = roadmap_text.find('{')
            end_idx = roadmap_text.rfind('}') + 1
            
            if start_idx >= 0 and end_idx > start_idx:
                roadmap_data = json.loads(roadmap_text[start_idx:end_idx])
                self.save_career_roadmap(career_title, roadmap_data)
                return roadmap_data
        except Exception as e:
            print(f"Error generating roadmap: {e}")
        
        return None

class CareerGuidanceApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Saathi - Advanced Career Guidance System 🎓")
        self.root.geometry("1100x800")
        self.chatbot = CareerChatbot()

        self.style = ttk.Style()
        self.style.theme_use("clam")
        
        # Custom styling
        self.style.configure("Header.TLabel", font=("Helvetica", 14, "bold"))
        self.style.configure("Accent.TButton", font=("Helvetica", 10, "bold"))

        setup_database()
        self.setup_ui()
        self.display_bot_message("👋 Welcome to Saathi! I'm your AI career counselor. Let's discover your perfect career path together! What's your name?")

    def setup_ui(self):
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.pack(fill=tk.BOTH, expand=True)

        self.tab_control = ttk.Notebook(main_frame)

        # Create tabs
        self.chat_tab = ttk.Frame(self.tab_control)
        self.profile_tab = ttk.Frame(self.tab_control)
        self.bookmarks_tab = ttk.Frame(self.tab_control)
        self.assessment_tab = ttk.Frame(self.tab_control)
        self.roadmap_tab = ttk.Frame(self.tab_control)
        self.goals_tab = ttk.Frame(self.tab_control)
        self.analytics_tab = ttk.Frame(self.tab_control)
        self.resources_tab = ttk.Frame(self.tab_control)

        self.tab_control.add(self.chat_tab, text="💬 Chat")
        self.tab_control.add(self.profile_tab, text="👤 Profile")
        self.tab_control.add(self.assessment_tab, text="📝 Assessments")
        self.tab_control.add(self.roadmap_tab, text="🗺️ Career Roadmap")
        self.tab_control.add(self.goals_tab, text="🎯 Goals")
        self.tab_control.add(self.bookmarks_tab, text="🔖 Bookmarks")
        self.tab_control.add(self.analytics_tab, text="📊 Analytics")
        self.tab_control.add(self.resources_tab, text="📚 Resources")

        self.tab_control.pack(fill=tk.BOTH, expand=True)

        # Setup all tabs
        self.setup_chat_tab()
        self.setup_profile_tab()
        self.setup_bookmarks_tab()
        self.setup_assessment_tab()
        self.setup_roadmap_tab()
        self.setup_goals_tab()
        self.setup_analytics_tab()
        self.setup_resources_tab()

        self.root.protocol("WM_DELETE_WINDOW", self.confirm_exit)

    def setup_chat_tab(self):
        """Enhanced chat interface with quick actions"""
        self.chat_frame = ttk.Frame(self.chat_tab)
        self.chat_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        # Quick actions bar
        actions_frame = ttk.Frame(self.chat_frame)
        actions_frame.pack(fill=tk.X, pady=(0, 10))

        ttk.Label(actions_frame, text="Quick Actions:", 
                 style="Header.TLabel").pack(side=tk.LEFT, padx=5)
        
        quick_actions = [
            ("🔍 Explore Careers", "Tell me about different career options"),
            ("💰 Salary Info", "What are high-paying careers?"),
            ("📈 Growing Fields", "Show me fastest growing careers"),
            ("🎓 Education Path", "What education do I need?")
        ]
        
        for label, message in quick_actions:
            btn = ttk.Button(actions_frame, text=label, 
                           command=lambda m=message: self.quick_action(m))
            btn.pack(side=tk.LEFT, padx=2)

        self.chat_display = scrolledtext.ScrolledText(
            self.chat_frame, wrap=tk.WORD, width=90, height=22, 
            font=("Helvetica", 11), bg="#f5f5f5")
        self.chat_display.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        self.chat_display.config(state=tk.DISABLED)

        self.progress = ttk.Progressbar(self.chat_tab, mode="indeterminate")
        self.progress.pack(fill=tk.X, padx=10, pady=5)
        self.progress.stop()

        input_frame = ttk.Frame(self.chat_tab)
        input_frame.pack(fill=tk.X, padx=10, pady=10)

        self.message_input = ttk.Entry(input_frame, width=80, font=("Helvetica", 11))
        self.message_input.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=5)
        self.message_input.bind("<Return>", self.send_message)

        send_button = ttk.Button(input_frame, text="Send 📤", 
                                command=self.send_message, style="Accent.TButton")
        send_button.pack(side=tk.RIGHT, padx=5)

        # Export chat button
        export_button = ttk.Button(input_frame, text="Export 💾", 
                                   command=self.export_chat)
        export_button.pack(side=tk.RIGHT, padx=5)

    def setup_profile_tab(self):
        """Enhanced profile with additional fields"""
        profile_canvas = tk.Canvas(self.profile_tab)
        scrollbar = ttk.Scrollbar(self.profile_tab, orient="vertical", 
                                 command=profile_canvas.yview)
        scrollable_frame = ttk.Frame(profile_canvas)

        scrollable_frame.bind(
            "<Configure>",
            lambda e: profile_canvas.configure(scrollregion=profile_canvas.bbox("all"))
        )

        profile_canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        profile_canvas.configure(yscrollcommand=scrollbar.set)

        # Basic Info Section
        basic_frame = ttk.LabelFrame(scrollable_frame, text="📋 Basic Information", 
                                    padding="10")
        basic_frame.pack(fill=tk.X, padx=10, pady=10)

        self.name_var = tk.StringVar()
        self.email_var = tk.StringVar()
        self.grade_var = tk.StringVar()

        ttk.Label(basic_frame, text="Name:").grid(row=0, column=0, sticky=tk.W, padx=5, pady=5)
        ttk.Entry(basic_frame, textvariable=self.name_var, width=40).grid(
            row=0, column=1, padx=5, pady=5)

        ttk.Label(basic_frame, text="Email:").grid(row=1, column=0, sticky=tk.W, padx=5, pady=5)
        ttk.Entry(basic_frame, textvariable=self.email_var, width=40).grid(
            row=1, column=1, padx=5, pady=5)

        ttk.Label(basic_frame, text="Education Level:").grid(
            row=2, column=0, sticky=tk.W, padx=5, pady=5)
        ttk.Combobox(basic_frame, textvariable=self.grade_var, width=38,
                    values=['High School', 'College Freshman', 'College Sophomore',
                           'College Junior', 'College Senior', 'Graduate Student',
                           'Working Professional']).grid(row=2, column=1, padx=5, pady=5)

        # Career Interests Section
        interests_frame = ttk.LabelFrame(scrollable_frame, 
                                        text="🎯 Interests & Preferences", padding="10")
        interests_frame.pack(fill=tk.X, padx=10, pady=10)

        self.interests_var = tk.StringVar()
        self.strengths_var = tk.StringVar()
        self.subjects_var = tk.StringVar()
        self.career_goals_var = tk.StringVar()

        fields = [
            ("Interests:", self.interests_var, "(e.g., technology, healthcare, art)"),
            ("Strengths:", self.strengths_var, "(e.g., problem-solving, communication)"),
            ("Favorite Subjects:", self.subjects_var, "(e.g., math, biology, history)"),
            ("Career Goals:", self.career_goals_var, "(e.g., become a doctor, start a business)")
        ]

        for i, (label, var, tip) in enumerate(fields):
            ttk.Label(interests_frame, text=label).grid(
                row=i, column=0, sticky=tk.W, padx=5, pady=5)
            ttk.Entry(interests_frame, textvariable=var, width=40).grid(
                row=i, column=1, padx=5, pady=5)
            ttk.Label(interests_frame, text=tip, foreground="gray").grid(
                row=i, column=2, sticky=tk.W, padx=5)

        # Academic Performance
        academic_frame = ttk.LabelFrame(scrollable_frame, 
                                       text="📚 Academic Profile", padding="10")
        academic_frame.pack(fill=tk.X, padx=10, pady=10)

        self.performance_var = tk.StringVar()
        
        ttk.Label(academic_frame, text="Academic Performance:").grid(
            row=0, column=0, sticky=tk.W, padx=5, pady=5)
        ttk.Combobox(academic_frame, textvariable=self.performance_var, width=38,
                    values=['Excellent (A/A+)', 'Very Good (B+/A-)', 'Good (B/B-)',
                           'Average (C+/C)', 'Below Average (C-/D+)', 
                           'Struggling (D/F)']).grid(row=0, column=1, padx=5, pady=5)

        # Work Preferences
        work_frame = ttk.LabelFrame(scrollable_frame, 
                                   text="💼 Work Preferences", padding="10")
        work_frame.pack(fill=tk.X, padx=10, pady=10)

        self.work_pref_var = tk.StringVar()
        self.location_var = tk.StringVar()
        self.salary_var = tk.StringVar()

        ttk.Label(work_frame, text="Work Environment:").grid(
            row=0, column=0, sticky=tk.W, padx=5, pady=5)
        ttk.Combobox(work_frame, textvariable=self.work_pref_var, width=38,
                    values=['Remote', 'On-site', 'Hybrid', 'Flexible', 
                           'Travel Required', 'No Preference']).grid(
            row=0, column=1, padx=5, pady=5)

        ttk.Label(work_frame, text="Location Preference:").grid(
            row=1, column=0, sticky=tk.W, padx=5, pady=5)
        ttk.Entry(work_frame, textvariable=self.location_var, width=40).grid(
            row=1, column=1, padx=5, pady=5)

        ttk.Label(work_frame, text="Salary Expectation:").grid(
            row=2, column=0, sticky=tk.W, padx=5, pady=5)
        ttk.Combobox(work_frame, textvariable=self.salary_var, width=38,
                    values=['<$40k', '$40k-$60k', '$60k-$80k', '$80k-$100k', 
                           '$100k-$150k', '>$150k', 'Not Important']).grid(
            row=2, column=1, padx=5, pady=5)

        # Save button
        button_frame = ttk.Frame(scrollable_frame)
        button_frame.pack(fill=tk.X, padx=10, pady=20)
        
        ttk.Button(button_frame, text="💾 Save Profile", 
                  command=self.save_user_profile, 
                  style="Accent.TButton").pack(side=tk.RIGHT, padx=5)

        profile_canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

    def setup_assessment_tab(self):
        """New: Career assessment interface"""
        ttk.Label(self.assessment_tab, text="Career Assessments", 
                 style="Header.TLabel").pack(pady=10)

        info_text = """Take career assessments to better understand your interests, 
personality, and skills. Results will help provide more accurate career recommendations."""
        
        ttk.Label(self.assessment_tab, text=info_text, 
                 wraplength=800).pack(pady=10)

        # Assessment buttons
        button_frame = ttk.Frame(self.assessment_tab)
        button_frame.pack(pady=20)

        assessments = [
            ("🧩 Holland Code Test", "Discover your personality type (RIASEC)", 
             self.start_holland_test),
            ("💪 Skills Assessment", "Evaluate your current skill levels", 
             self.start_skills_assessment),
            ("🎨 Interest Inventory", "Deep dive into your interests", 
             self.start_interest_inventory)
        ]

        for title, desc, command in assessments:
            frame = ttk.LabelFrame(button_frame, text=title, padding="20")
            frame.pack(fill=tk.X, pady=10, padx=20)
            
            ttk.Label(frame, text=desc).pack(pady=5)
            ttk.Button(frame, text="Start Assessment", 
                      command=command, style="Accent.TButton").pack(pady=5)

        # Results display
        results_frame = ttk.LabelFrame(self.assessment_tab, 
                                      text="📊 Previous Results", padding="10")
        results_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)

        self.results_text = scrolledtext.ScrolledText(
            results_frame, wrap=tk.WORD, height=15, font=("Helvetica", 10))
        self.results_text.pack(fill=tk.BOTH, expand=True)

    def setup_roadmap_tab(self):
        """New: Career roadmap visualization"""
        ttk.Label(self.roadmap_tab, text="Career Roadmap Generator", 
                 style="Header.TLabel").pack(pady=10)

        input_frame = ttk.Frame(self.roadmap_tab)
        input_frame.pack(pady=20)

        ttk.Label(input_frame, text="Select a career to generate roadmap:").pack(
            side=tk.LEFT, padx=5)
        
        self.roadmap_career_var = tk.StringVar()
        career_choices = ['Software Developer', 'Registered Nurse', 'Accountant',
                         'Elementary School Teacher', 'Industrial Engineer',
                         'Marketing Manager', 'Data Scientist', 'Pharmacist']
        
        ttk.Combobox(input_frame, textvariable=self.roadmap_career_var, 
                    values=career_choices, width=30).pack(side=tk.LEFT, padx=5)
        
        ttk.Button(input_frame, text="Generate Roadmap 🗺️", 
                  command=self.generate_roadmap, 
                  style="Accent.TButton").pack(side=tk.LEFT, padx=5)

        # Roadmap display
        self.roadmap_display = scrolledtext.ScrolledText(
            self.roadmap_tab, wrap=tk.WORD, height=25, 
            font=("Courier", 10), bg="#f9f9f9")
        self.roadmap_display.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)

    def setup_goals_tab(self):
        """New: Goal tracking system"""
        ttk.Label(self.goals_tab, text="Career Goals Tracker", 
                 style="Header.TLabel").pack(pady=10)

        # Add goal section
        add_frame = ttk.LabelFrame(self.goals_tab, text="➕ Add New Goal", 
                                  padding="10")
        add_frame.pack(fill=tk.X, padx=20, pady=10)

        self.goal_title_var = tk.StringVar()
        self.goal_desc_var = tk.StringVar()
        self.goal_date_var = tk.StringVar()

        ttk.Label(add_frame, text="Goal Title:").grid(
            row=0, column=0, sticky=tk.W, padx=5, pady=5)
        ttk.Entry(add_frame, textvariable=self.goal_title_var, width=40).grid(
            row=0, column=1, padx=5, pady=5)

        ttk.Label(add_frame, text="Description:").grid(
            row=1, column=0, sticky=tk.W, padx=5, pady=5)
        ttk.Entry(add_frame, textvariable=self.goal_desc_var, width=40).grid(
            row=1, column=1, padx=5, pady=5)

        ttk.Label(add_frame, text="Target Date:").grid(
            row=2, column=0, sticky=tk.W, padx=5, pady=5)
        ttk.Entry(add_frame, textvariable=self.goal_date_var, width=40).grid(
            row=2, column=1, padx=5, pady=5)
        ttk.Label(add_frame, text="(YYYY-MM-DD)", foreground="gray").grid(
            row=2, column=2, sticky=tk.W)

        ttk.Button(add_frame, text="Add Goal", 
                  command=self.add_new_goal).grid(row=3, column=1, pady=10)

        # Goals list
        list_frame = ttk.LabelFrame(self.goals_tab, text="📋 Your Goals", 
                                   padding="10")
        list_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)

        columns = ('id', 'title', 'description', 'target_date', 'status')
        self.goals_tree = ttk.Treeview(list_frame, columns=columns, 
                                      show='headings', height=15)

        for col in columns:
            self.goals_tree.heading(col, text=col.title().replace('_', ' '))
            self.goals_tree.column(col, width=150)

        scrollbar = ttk.Scrollbar(list_frame, orient=tk.VERTICAL, 
                                 command=self.goals_tree.yview)
        self.goals_tree.configure(yscroll=scrollbar.set)

        self.goals_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        # Action buttons
        action_frame = ttk.Frame(self.goals_tab)
        action_frame.pack(pady=10)

        ttk.Button(action_frame, text="✅ Mark Complete", 
                  command=self.mark_goal_complete).pack(side=tk.LEFT, padx=5)
        ttk.Button(action_frame, text="🔄 Refresh", 
                  command=self.load_goals).pack(side=tk.LEFT, padx=5)

    def setup_analytics_tab(self):
        """New: Analytics and visualizations"""
        ttk.Label(self.analytics_tab, text="Career Analytics Dashboard", 
                 style="Header.TLabel").pack(pady=10)

        # Create notebook for different analytics
        analytics_notebook = ttk.Notebook(self.analytics_tab)
        analytics_notebook.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)

        # Salary comparison tab
        salary_frame = ttk.Frame(analytics_notebook)
        analytics_notebook.add(salary_frame, text="💰 Salary Insights")

        # Career growth tab
        growth_frame = ttk.Frame(analytics_notebook)
        analytics_notebook.add(growth_frame, text="📈 Growth Trends")

        # Skills demand tab
        skills_frame = ttk.Frame(analytics_notebook)
        analytics_notebook.add(skills_frame, text="🎯 Skills Demand")

        # Generate buttons
        ttk.Button(salary_frame, text="Generate Salary Chart", 
                  command=lambda: self.show_salary_chart(salary_frame)).pack(pady=20)
        ttk.Button(growth_frame, text="Generate Growth Chart", 
                  command=lambda: self.show_growth_chart(growth_frame)).pack(pady=20)
        ttk.Button(skills_frame, text="Show Skills Analysis", 
                  command=lambda: self.show_skills_analysis(skills_frame)).pack(pady=20)

    def setup_resources_tab(self):
        """New: Learning resources and recommendations"""
        ttk.Label(self.resources_tab, text="Learning Resources", 
                 style="Header.TLabel").pack(pady=10)

        # Resource categories
        categories = ttk.Notebook(self.resources_tab)
        categories.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)

        # Online Courses
        courses_frame = ttk.Frame(categories)
        categories.add(courses_frame, text="🎓 Courses")
        
        courses_text = scrolledtext.ScrolledText(courses_frame, wrap=tk.WORD, 
                                                height=20, font=("Helvetica", 10))
        courses_text.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        courses_text.insert('1.0', """
📚 Recommended Online Learning Platforms:

1. Coursera (www.coursera.org)
   - University-level courses
   - Professional certificates
   - Specializations in various fields

2. edX (www.edx.org)
   - Courses from top universities
   - MicroMasters programs
   - Professional certificates

3. Udacity (www.udacity.com)
   - Nanodegree programs
   - Focus on tech and business skills
   - Project-based learning

4. LinkedIn Learning
   - Professional development courses
   - Business and tech skills
   - Career advancement paths

5. Khan Academy (www.khanacademy.org)
   - Free educational content
   - Math, science, and more
   - Self-paced learning
        """)
        courses_text.config(state=tk.DISABLED)

        # Books
        books_frame = ttk.Frame(categories)
        categories.add(books_frame, text="📖 Books")
        
        books_text = scrolledtext.ScrolledText(books_frame, wrap=tk.WORD, 
                                              height=20, font=("Helvetica", 10))
        books_text.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        books_text.insert('1.0', """
📖 Career Development Books:

1. "What Color Is Your Parachute?" - Richard N. Bolles
   - Classic career guide
   - Self-assessment tools

2. "Designing Your Life" - Bill Burnett & Dave Evans
   - Design thinking for careers
   - Practical exercises

3. "Range" - David Epstein
   - Benefits of broad experience
   - Generalist vs specialist

4. "The Pathfinder" - Nicholas Lore
   - Career decision-making
   - Finding your calling

5. "So Good They Can't Ignore You" - Cal Newport
   - Building career capital
   - Following passion vs building skills
        """)
        books_text.config(state=tk.DISABLED)

        # Certifications
        certs_frame = ttk.Frame(categories)
        categories.add(certs_frame, text="🏆 Certifications")

        certs_text = scrolledtext.ScrolledText(certs_frame, wrap=tk.WORD, 
                                              height=20, font=("Helvetica", 10))
        certs_text.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        certs_text.insert('1.0', """
🏆 Popular Professional Certifications:

Technology:
- AWS Certified Solutions Architect
- Google Cloud Professional
- CompTIA certifications
- Certified Information Systems Security Professional (CISSP)

Business:
- Project Management Professional (PMP)
- Certified Public Accountant (CPA)
- Six Sigma certifications
- Certified Financial Planner (CFP)

Healthcare:
- Nursing certifications (RN, APRN)
- Healthcare Management certificates
- Medical coding certifications

Marketing:
- Google Analytics Certification
- HubSpot Content Marketing
- Facebook Blueprint Certification
        """)
        certs_text.config(state=tk.DISABLED)

    def setup_bookmarks_tab(self):
        """Enhanced bookmarks with filtering"""
        toolbar = ttk.Frame(self.bookmarks_tab)
        toolbar.pack(fill=tk.X, pady=10)

        ttk.Label(toolbar, text="Filter by:", 
                 style="Header.TLabel").pack(side=tk.LEFT, padx=10)
        
        self.bookmark_filter_var = tk.StringVar(value="all")
        ttk.Radiobutton(toolbar, text="All", variable=self.bookmark_filter_var, 
                       value="all", command=self.load_bookmarks).pack(side=tk.LEFT, padx=5)
        ttk.Radiobutton(toolbar, text="Careers", variable=self.bookmark_filter_var, 
                       value="career", command=self.load_bookmarks).pack(side=tk.LEFT, padx=5)
        ttk.Radiobutton(toolbar, text="Courses", variable=self.bookmark_filter_var, 
                       value="course", command=self.load_bookmarks).pack(side=tk.LEFT, padx=5)
        ttk.Radiobutton(toolbar, text="Colleges", variable=self.bookmark_filter_var, 
                       value="college", command=self.load_bookmarks).pack(side=tk.LEFT, padx=5)

        self.bookmarks_frame = ttk.Frame(self.bookmarks_tab, padding="10")
        self.bookmarks_frame.pack(fill=tk.BOTH, expand=True)

        columns = ('type', 'name', 'details', 'date')
        self.bookmarks_tree = ttk.Treeview(self.bookmarks_frame, columns=columns, 
                                          show='headings', height=20)

        for col in columns:
            self.bookmarks_tree.heading(col, text=col.title())
            self.bookmarks_tree.column(col, width=200)

        scrollbar = ttk.Scrollbar(self.bookmarks_frame, orient=tk.VERTICAL, 
                                 command=self.bookmarks_tree.yview)
        self.bookmarks_tree.configure(yscroll=scrollbar.set)

        self.bookmarks_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        button_frame = ttk.Frame(self.bookmarks_tab)
        button_frame.pack(pady=10)

        ttk.Button(button_frame, text="🔄 Refresh Bookmarks", 
                  command=self.load_bookmarks).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="📥 Export Bookmarks", 
                  command=self.export_bookmarks).pack(side=tk.LEFT, padx=5)

    # Chat functionality
    def display_bot_message(self, message):
        self.chat_display.config(state=tk.NORMAL)
        self.chat_display.insert(tk.END, "🤖 Saathi: " + message + "\n\n")
        self.chat_display.see(tk.END)
        self.chat_display.config(state=tk.DISABLED)

    def display_user_message(self, message):
        self.chat_display.config(state=tk.NORMAL)
        self.chat_display.insert(tk.END, "👤 You: " + message + "\n\n")
        self.chat_display.see(tk.END)
        self.chat_display.config(state=tk.DISABLED)

    def quick_action(self, message):
        """Handle quick action buttons"""
        self.message_input.delete(0, tk.END)
        self.message_input.insert(0, message)
        self.send_message()

    def send_message(self, event=None):
        user_message = self.message_input.get().strip()
        if not user_message:
            return

        self.display_user_message(user_message)
        self.message_input.delete(0, tk.END)

        # Handle special commands
        if user_message.lower().startswith("bookmark "):
            parts = user_message[9:].split(":", 1)
            if len(parts) == 2:
                bookmark_type = parts[0].strip().lower()
                name = parts[1].strip()
                self.chatbot.add_bookmark(bookmark_type, name, "Added from chat")
                self.display_bot_message(f"✅ Bookmarked {bookmark_type}: {name}")
                self.load_bookmarks()
                return
        
        if user_message.lower().startswith("compare "):
            self.handle_career_comparison(user_message[8:])
            return

        if "roadmap" in user_message.lower():
            self.display_bot_message(
                "I can create a detailed career roadmap! Go to the 🗺️ Career Roadmap tab and select a career.")
            return

        self.progress.start()
        self.root.update()

        response = self.chatbot.generate_response(user_message)

        self.progress.stop()
        self.display_bot_message(response)

    def handle_career_comparison(self, careers_str):
        """Handle career comparison requests"""
        careers = [c.strip() for c in careers_str.split(" vs ")]
        if len(careers) == 2:
            comparison = self.chatbot.career_data.compare_careers(careers[0], careers[1])
            if comparison:
                c1 = comparison['career1']
                c2 = comparison['career2']
                
                result = f"""
📊 Career Comparison: {c1['Title']} vs {c2['Title']}

💰 Salary:
- {c1['Title']}: ${c1['Median_Salary']:,}/year
- {c2['Title']}: ${c2['Median_Salary']:,}/year
- Difference: ${abs(comparison['salary_diff']):,}

📈 Job Growth:
- {c1['Title']}: {c1['Growth_Rate']}%
- {c2['Title']}: {c2['Growth_Rate']}%
- Difference: {abs(comparison['growth_diff'])}%

🎓 Education:
- {c1['Title']}: {c1['Education']}
- {c2['Title']}: {c2['Education']}

💼 Work Environment:
- {c1['Title']}: {c1['Work_Environment']}
- {c2['Title']}: {c2['Work_Environment']}

🔮 Job Outlook:
- {c1['Title']}: {c1['Job_Outlook']}
- {c2['Title']}: {c2['Job_Outlook']}
                """
                self.display_bot_message(result)
            else:
                self.display_bot_message("❌ Sorry, I couldn't find information for one or both of those careers.")
        else:
            self.display_bot_message("Please use format: compare Career1 vs Career2")

    def export_chat(self):
        """Export chat history"""
        filename = filedialog.asksaveasfilename(
            defaultextension=".txt",
            filetypes=[("Text files", "*.txt"), ("All files", "*.*")]
        )
        
        if filename:
            with open(filename, 'w', encoding='utf-8') as f:
                f.write("Career Guidance Chat History\n")
                f.write(f"Exported: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
                f.write("=" * 80 + "\n\n")
                
                for exchange in self.chatbot.conversation_history:
                    f.write(f"[{exchange['timestamp']}]\n")
                    f.write(f"You: {exchange['user']}\n")
                    f.write(f"Saathi: {exchange['bot']}\n\n")
            
            messagebox.showinfo("Success", f"Chat exported to {filename}")

    # Profile functionality
    def save_user_profile(self):
        name = self.name_var.get().strip()
        email = self.email_var.get().strip()
        grade = self.grade_var.get()

        if not name or not email:
            messagebox.showerror("Error", "Name and email are required!")
            return

        self.chatbot.register_user(name, email, grade)

        profile_data = {
            'interests': [i.strip() for i in self.interests_var.get().split(',') if i.strip()],
            'strengths': [s.strip() for s in self.strengths_var.get().split(',') if s.strip()],
            'subjects': [s.strip() for s in self.subjects_var.get().split(',') if s.strip()],
            'academic_performance': self.performance_var.get(),
            'personality_traits': [],
            'career_goals': self.career_goals_var.get(),
            'work_preferences': self.work_pref_var.get(),
            'location_preference': self.location_var.get(),
            'salary_expectation': self.salary_var.get()
        }

        if self.chatbot.save_profile(profile_data):
            messagebox.showinfo("Success", "✅ Profile saved successfully!")
            self.tab_control.select(0)
            
            recommendations = self.chatbot.get_career_recommendations()
            if recommendations:
                rec_text = f"Great, {name}! Based on your profile, here are your top career matches:\n\n"
                for i, (career, score, desc, salary, growth) in enumerate(recommendations[:5], 1):
                    rec_text += f"{i}. {career}\n   💰 ${salary:,}/year | 📈 {growth}% growth\n   {desc}\n\n"
                self.display_bot_message(rec_text)
            else:
                self.display_bot_message(f"Thanks {name}! What would you like to explore?")
        else:
            messagebox.showerror("Error", "Failed to save profile.")

    # Assessment functionality
    def start_holland_test(self):
        """Start Holland Code assessment"""
        test_window = tk.Toplevel(self.root)
        test_window.title("Holland Code (RIASEC) Assessment")
        test_window.geometry("700x600")

        ttk.Label(test_window, text="Holland Code Personality Assessment", 
                 style="Header.TLabel").pack(pady=20)
        
        ttk.Label(test_window, text="Rate each statement from 1 (Strongly Disagree) to 5 (Strongly Agree)", 
                 wraplength=600).pack(pady=10)

        canvas = tk.Canvas(test_window)
        scrollbar = ttk.Scrollbar(test_window, orient="vertical", command=canvas.yview)
        scrollable_frame = ttk.Frame(canvas)

        scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )

        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)

        responses = []
        
        for i, (question, category) in enumerate(self.chatbot.assessment_engine.holland_questions):
            frame = ttk.Frame(scrollable_frame)
            frame.pack(fill=tk.X, padx=20, pady=10)
            
            ttk.Label(frame, text=f"{i+1}. {question}", 
                     wraplength=500).pack(anchor=tk.W, pady=5)
            
            var = tk.IntVar(value=3)
            responses.append(var)
            
            scale_frame = ttk.Frame(frame)
            scale_frame.pack(anchor=tk.W, padx=20)
            
            ttk.Scale(scale_frame, from_=1, to=5, variable=var, 
                     orient=tk.HORIZONTAL, length=300).pack(side=tk.LEFT)
            ttk.Label(scale_frame, textvariable=var).pack(side=tk.LEFT, padx=10)

        canvas.pack(side="left", fill="both", expand=True, padx=10, pady=10)
        scrollbar.pack(side="right", fill="y")

        def submit_assessment():
            scores = [var.get() for var in responses]
            results = self.chatbot.assessment_engine.conduct_holland_assessment(scores)
            
            self.chatbot.save_assessment('Holland Code', results, 
                                        sum(results['scores'].values()))
            
            result_text = f"""
🎯 Your Holland Code: {results['code']}

Primary Personality Type: {results['primary']}

Detailed Scores:
"""
            for category, score in sorted(results['scores'].items(), 
                                        key=lambda x: x[1], reverse=True):
                result_text += f"- {category}: {score}/30\n"
            
            result_text += "\n📚 Career matches for your type will be added to recommendations!"
            
            self.results_text.delete('1.0', tk.END)
            self.results_text.insert('1.0', result_text)
            
            messagebox.showinfo("Assessment Complete", 
                              f"Your Holland Code is: {results['code']}")
            test_window.destroy()
            self.tab_control.select(3)  # Switch to assessment tab

        ttk.Button(test_window, text="Submit Assessment", 
                  command=submit_assessment, 
                  style="Accent.TButton").pack(pady=20)

    def start_skills_assessment(self):
        """Start skills assessment"""
        test_window = tk.Toplevel(self.root)
        test_window.title("Skills Assessment")
        test_window.geometry("700x500")

        ttk.Label(test_window, text="Skills Assessment", 
                 style="Header.TLabel").pack(pady=20)
        
        ttk.Label(test_window, text="Rate your proficiency in each area", 
                 wraplength=600).pack(pady=10)

        responses = {}
        
        canvas = tk.Canvas(test_window)
        scrollbar = ttk.Scrollbar(test_window, orient="vertical", command=canvas.yview)
        scrollable_frame = ttk.Frame(canvas)

        scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )

        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)

        for category, questions in self.chatbot.assessment_engine.skills_assessment.items():
            cat_frame = ttk.LabelFrame(scrollable_frame, text=category.title(), 
                                      padding="10")
            cat_frame.pack(fill=tk.X, padx=20, pady=10)
            
            for question in questions:
                q_frame = ttk.Frame(cat_frame)
                q_frame.pack(fill=tk.X, pady=5)
                
                ttk.Label(q_frame, text=question, wraplength=400).pack(anchor=tk.W)
                
                var = tk.IntVar(value=3)
                responses[question] = var
                
                ttk.Scale(q_frame, from_=1, to=5, variable=var, 
                         orient=tk.HORIZONTAL, length=300).pack(anchor=tk.W, padx=20)

        canvas.pack(side="left", fill="both", expand=True, padx=10, pady=10)
        scrollbar.pack(side="right", fill="y")

        def submit_skills():
            scores_dict = {q: var.get() for q, var in responses.items()}
            results = self.chatbot.assessment_engine.conduct_skills_assessment(scores_dict)
            
            avg_score = sum(results.values()) / len(results)
            self.chatbot.save_assessment('Skills Assessment', results, int(avg_score))
            
            result_text = "🎯 Your Skill Profile:\n\n"
            for category, score in sorted(results.items(), key=lambda x: x[1], reverse=True):
                bar = "█" * int(score/10) + "░" * (10 - int(score/10))
                result_text += f"{category.title()}: {bar} {score:.1f}%\n"
            
            result_text += "\n💡 Focus on improving lower-scoring areas for career growth!"
            
            self.results_text.delete('1.0', tk.END)
            self.results_text.insert('1.0', result_text)
            
            messagebox.showinfo("Assessment Complete", "Skills assessment saved!")
            test_window.destroy()
            self.tab_control.select(3)

        ttk.Button(test_window, text="Submit Assessment", 
                  command=submit_skills, 
                  style="Accent.TButton").pack(pady=20)

    def start_interest_inventory(self):
        """Start interest inventory"""
        messagebox.showinfo("Interest Inventory", 
                          "This feature allows you to explore your interests in depth. " +
                          "Complete your profile in the Profile tab for personalized recommendations!")
        self.tab_control.select(1)

    # Roadmap functionality
    def generate_roadmap(self):
        """Generate career roadmap"""
        career = self.roadmap_career_var.get()
        if not career:
            messagebox.showwarning("Warning", "Please select a career first!")
            return

        self.roadmap_display.delete('1.0', tk.END)
        self.roadmap_display.insert('1.0', "🔄 Generating roadmap... Please wait...\n")
        self.root.update()

        roadmap = self.chatbot.generate_career_roadmap(career)
        
        if roadmap:
            display_text = f"🗺️ Career Roadmap: {career}\n"
            display_text += "=" * 60 + "\n\n"
            
            for key, value in roadmap.items():
                display_text += f"📍 {key}:\n"
                if isinstance(value, list):
                    for item in value:
                        display_text += f"   • {item}\n"
                else:
                    display_text += f"   {value}\n"
                display_text += "\n"
            
            self.roadmap_display.delete('1.0', tk.END)
            self.roadmap_display.insert('1.0', display_text)
        else:
            self.roadmap_display.delete('1.0', tk.END)
            self.roadmap_display.insert('1.0', 
                f"❌ Could not generate roadmap. Please try again or contact support.")

    # Goals functionality
    def add_new_goal(self):
        """Add a new career goal"""
        title = self.goal_title_var.get().strip()
        desc = self.goal_desc_var.get().strip()
        date = self.goal_date_var.get().strip()

        if not title:
            messagebox.showwarning("Warning", "Goal title is required!")
            return

        if self.chatbot.add_goal(title, desc, date):
            messagebox.showinfo("Success", "✅ Goal added successfully!")
            self.goal_title_var.set("")
            self.goal_desc_var.set("")
            self.goal_date_var.set("")
            self.load_goals()
        else:
            messagebox.showerror("Error", "Failed to add goal. Please login first.")

    def load_goals(self):
        """Load goals from database"""
        for item in self.goals_tree.get_children():
            self.goals_tree.delete(item)

        for goal in self.chatbot.get_goals():
            status = "✅ Complete" if goal['completed'] else "⏳ In Progress"
            self.goals_tree.insert('', tk.END, values=(
                goal['id'], goal['title'], goal['description'], 
                goal['target_date'], status
            ))

    def mark_goal_complete(self):
        """Mark selected goal as complete"""
        selection = self.goals_tree.selection()
        if not selection:
            messagebox.showwarning("Warning", "Please select a goal first!")
            return

        item = self.goals_tree.item(selection[0])
        goal_id = item['values'][0]
        
        self.chatbot.complete_goal(goal_id)
        messagebox.showinfo("Success", "🎉 Goal marked as complete!")
        self.load_goals()

    # Analytics functionality
    def show_salary_chart(self, parent):
        """Display salary comparison chart"""
        for widget in parent.winfo_children():
            if isinstance(widget, tk.Canvas):
                widget.destroy()

        fig, ax = plt.subplots(figsize=(10, 6))
        
        careers = self.chatbot.career_data.career_data['Title'].tolist()[:8]
        salaries = self.chatbot.career_data.career_data['Median_Salary'].tolist()[:8]
        
        colors = plt.cm.viridis(np.linspace(0, 1, len(careers)))
        bars = ax.barh(careers, salaries, color=colors)
        
        ax.set_xlabel('Median Annual Salary ($)', fontsize=12)
        ax.set_title('Career Salary Comparison', fontsize=14, fontweight='bold')
        ax.grid(axis='x', alpha=0.3)
        
        for i, (bar, salary) in enumerate(zip(bars, salaries)):
            ax.text(salary + 2000, bar.get_y() + bar.get_height()/2, 
                   f'${salary:,}', va='center', fontsize=9)
        
        plt.tight_layout()
        
        canvas = FigureCanvasTkAgg(fig, parent)
        canvas.draw()
        canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True, padx=20, pady=20)

    def show_growth_chart(self, parent):
        """Display career growth trends"""
        for widget in parent.winfo_children():
            if isinstance(widget, tk.Canvas):
                widget.destroy()

        fig, ax = plt.subplots(figsize=(10, 6))
        
        careers = self.chatbot.career_data.career_data['Title'].tolist()[:8]
        growth = self.chatbot.career_data.career_data['Growth_Rate'].tolist()[:8]
        
        colors = ['green' if g > 10 else 'orange' if g > 5 else 'red' for g in growth]
        bars = ax.bar(range(len(careers)), growth, color=colors, alpha=0.7)
        
        ax.set_xticks(range(len(careers)))
        ax.set_xticklabels(careers, rotation=45, ha='right')
        ax.set_ylabel('Projected Growth Rate (%)', fontsize=12)
        ax.set_title('Career Growth Projections (Next 10 Years)', 
                    fontsize=14, fontweight='bold')
        ax.grid(axis='y', alpha=0.3)
        ax.axhline(y=7, color='blue', linestyle='--', alpha=0.5, label='Average Growth')
        
        for i, (bar, g) in enumerate(zip(bars, growth)):
            ax.text(bar.get_x() + bar.get_width()/2, g + 0.5, 
                   f'{g}%', ha='center', fontsize=9, fontweight='bold')
        
        ax.legend()
        plt.tight_layout()
        
        canvas = FigureCanvasTkAgg(fig, parent)
        canvas.draw()
        canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True, padx=20, pady=20)

    def show_skills_analysis(self, parent):
        """Display skills demand analysis"""
        for widget in parent.winfo_children():
            if isinstance(widget, tk.Canvas):
                widget.destroy()

        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 5))
        
        # Technical skills
        tech_skills = ['Programming', 'Data Analysis', 'Engineering', 
                      'Mathematics', 'Statistics']
        tech_demand = [85, 78, 72, 65, 70]
        
        ax1.pie(tech_demand, labels=tech_skills, autopct='%1.1f%%', 
               startangle=90, colors=plt.cm.Set3.colors)
        ax1.set_title('Technical Skills Demand', fontweight='bold')
        
        # Soft skills
        soft_skills = ['Communication', 'Leadership', 'Problem Solving', 
                      'Creativity', 'Teamwork']
        soft_demand = [90, 75, 88, 70, 82]
        
        ax2.pie(soft_demand, labels=soft_skills, autopct='%1.1f%%', 
               startangle=90, colors=plt.cm.Pastel1.colors)
        ax2.set_title('Soft Skills Demand', fontweight='bold')
        
        plt.tight_layout()
        
        canvas = FigureCanvasTkAgg(fig, parent)
        canvas.draw()
        canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True, padx=20, pady=20)

    # Bookmarks functionality
    def load_bookmarks(self):
        """Load bookmarks with optional filtering"""
        for item in self.bookmarks_tree.get_children():
            self.bookmarks_tree.delete(item)

        filter_type = self.bookmark_filter_var.get()
        
        for bookmark in self.chatbot.get_bookmarks():
            if filter_type == "all" or bookmark['type'] == filter_type:
                self.bookmarks_tree.insert('', tk.END, values=(
                    bookmark['type'], bookmark['name'], 
                    bookmark['details'], bookmark['timestamp']
                ))

    def export_bookmarks(self):
        """Export bookmarks to file"""
        filename = filedialog.asksaveasfilename(
            defaultextension=".json",
            filetypes=[("JSON files", "*.json"), ("All files", "*.*")]
        )
        
        if filename:
            bookmarks = self.chatbot.get_bookmarks()
            with open(filename, 'w', encoding='utf-8') as f:
                json.dump(bookmarks, f, indent=2)
            
            messagebox.showinfo("Success", f"Bookmarks exported to {filename}")

    def confirm_exit(self):
        """Confirm before exiting"""
        if messagebox.askokcancel("Quit", "Do you want to exit Saathi?"):
            self.root.destroy()

def main():
    root = tk.Tk()
    app = CareerGuidanceApp(root)
    root.mainloop()

if __name__ == "__main__":
    main()