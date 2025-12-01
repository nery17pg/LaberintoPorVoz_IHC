# 🟫 **The Capibara of 8 — Voice-Controlled Maze Game**
*A Python project for the Human–Computer Interaction (HCI) course*

## 🎮 **Overview**
**The Capibara of 8** is a voice-controlled maze game developed in Python using `pygame`, `speech_recognition`, and multithreading.
Players guide a capybara through a maze using simple voice commands such as **“Arriba”, “Abajo”, “Izquierda”, “Derecha”**, and **“Iniciar”**.

The project applies key **Human–Computer Interaction (HCI)** principles, focusing on cognitive load reduction, multimodal feedback, and accessible interaction.
The goal is to create a game that players of different reading speeds, abilities, and preferences can enjoy without time pressure or information overload.

## 🧩 **Main Features**
* Voice-controlled movement using SpeechRecognition
* Step-by-step tutorial with images and icons
* Player-controlled pace (no text automatically disappears)
* Clear visual + verbal cues for all instructions
* Non-continuous movement (one command = one step)
* High-contrast icons to help comprehension
* No time limits during tutorial or instructions
* Safe and calm pacing designed for cognitive accessibility

## 🛠 **Technologies Used**
The project was built using:
```python
import pygame
import speech_recognition as sr
import threading
import time
import sys
import queue
```

## 📦 **Installation**
Before running the game, install the required packages:
```bash
pip install pygame speechrecognition pyaudio
```
> Note: On Windows, `pyaudio` may require installing a wheel file if the default installation fails.
---

## 🚀 **How to Run**
```bash
python main.py
```
(Replace `main.py` with the actual name of your game file.)

## 🧠 **HCI Guidelines Applied**
### **1. Giving players full control over the pace of information**
*(Cognitive / Thinking)*
Many games advance text automatically, causing players to miss instructions.
To prevent this:
* The tutorial only advances when the player says **“Next”**.
* The game starts only when the player says **“Play”**.
* No instructional screen has a timer.
* Players process information at their own rhythm.
This avoids stress, supports players needing more time, and prevents situations where users get stuck simply because a message disappeared too fast.
#### **In-game applications**
* Tutorial steps wait indefinitely until the voice command **“Next”** is recognized.
* The game does not begin automatically; it waits for **“Play”**.
* Movement is discrete: one command = one movement step.
* Players can stop talking at any moment to rest or think, without penalty.
This pacing supports planning, reduces anxiety, and offers natural breaks—beneficial for players with cognitive difficulties, fatigue, or anxiety.
---

### **2. Reinforcing essential information with visual and verbal cues**
*(Cognitive / Perception / Understanding)*
Relying only on text can exclude players who struggle with small fonts, reading comprehension, or attention.
To avoid this:
* **All instructions are paired with icons and images.**
* Icons are large, high-contrast, and easy to distinguish.
* Movement commands (Up, Down, Left, Right) appear with directional arrows.
* Actions like “Play” show a large button icon or microphone symbol.
* Verbal explanations accompany text for players who rely more on audio.
This multimodal design decreases cognitive load, improves comprehension, and supports users with low vision, dyslexia, or difficulty processing textual information.
#### **Why this matters**
* Visual icons provide immediate meaning without reading full paragraphs.
* Players who forget a command can rely on the images as constant reminders.
* The game flow remains smooth even though users alternate between reading and speaking.
By ensuring information is **never presented in only one modality**, the game becomes more intuitive, accessible, and friendly to a wider audience.
---

## 🐾 **Gameplay Summary**
1. Tutorial shows icons + text + verbal prompts.
2. Player says **“Empezar”** to start.
3. Player says **“Siguiente”** to continue.
4. When ready, player says **“Iniciar”**.
5. The capybara moves one step at a time based on voice commands.
6. The player reaches the goal at their own pace.

## 👤 **Author**
Created by **Nereyda Pérez for the *Human–Computer Interaction* course.


Si quieres, te hago también una **versión en español**, o te genero **imágenes para el tutorial**, o incluso un **README con badges y diseño fancy de GitHub**.
