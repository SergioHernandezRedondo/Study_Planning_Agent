# 📚 Study Planner AI

Study Planner AI is an intelligent desktop application that automatically generates personalized study schedules from academic materials such as PDF files, Markdown notes, and text documents.

The application uses Large Language Models (LLMs) to:

- Extract topics and subtopics from documents
- Generate summaries
- Create progressive study plans
- Build review questions
- Schedule sessions intelligently
- Synchronize events with Google Calendar
- Upload study material and quizzes to Google Drive

The project combines AI-powered document understanding with automatic calendar planning to create a fully automated study assistant.

---

# ✨ Features

## 📄 Multi-format Document Support

Supported formats:

- PDF
- Markdown (`.md`)
- Plain text (`.txt`)

The system automatically extracts text from uploaded files and processes the content using LLMs.

---

## 🧠 AI Topic Extraction

The application analyzes uploaded study materials and extracts:

- Main topics
- Subtopics
- Short summaries

Example:

```json
{
  "topics": [
    {
      "name": "Reinforcement Learning",
      "subtopics": [
        "Q-Learning",
        "Policy Gradient"
      ],
      "summary": "Introduction to RL algorithms and exploration strategies."
    }
  ]
}
