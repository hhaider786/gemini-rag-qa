"""
WWII QA System - Final Polished Version
"""

import gradio as gr
from main import WWIIQASystem
from typing import List, Tuple
import json
import os
from datetime import datetime

custom_css = """
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');

.gradio-container {
    font-family: 'Inter', -apple-system, system-ui, sans-serif !important;
    background: #0f172a !important;
}

.chatbot-container {
    background: #1e293b !important;
    border-radius: 16px !important;
    box-shadow: 0 4px 20px rgba(0,0,0,0.3) !important;
    padding: 24px !important;
    border: 1px solid #334155 !important;
}

.chatbot {
    border: none !important;
    background: transparent !important;
}

.message.user {
    background: linear-gradient(135deg, #3b82f6 0%, #2563eb 100%) !important;
    color: white !important;
    border-radius: 16px 16px 4px 16px !important;
    padding: 14px 18px !important;
    margin: 10px 0 !important;
    box-shadow: 0 2px 8px rgba(59, 130, 246, 0.3) !important;
}

.message.bot {
    background: #334155 !important;
    color: #e2e8f0 !important;
    border: 1px solid #475569 !important;
    border-radius: 16px 16px 16px 4px !important;
    padding: 16px 20px !important;
    margin: 10px 0 !important;
    box-shadow: 0 2px 8px rgba(0,0,0,0.2) !important;
    line-height: 1.7 !important;
}

.message.bot h1, .message.bot h2, .message.bot h3, .message.bot h4 {
    color: #f1f5f9 !important;
    font-weight: 700 !important;
    margin-top: 20px !important;
    margin-bottom: 12px !important;
}

.message.bot h1 { font-size: 24px !important; }
.message.bot h2 { font-size: 20px !important; }
.message.bot h3 { font-size: 18px !important; }
.message.bot h4 { font-size: 16px !important; }

.message.bot p {
    margin: 12px 0 !important;
    color: #cbd5e1 !important;
    font-size: 15px !important;
    line-height: 1.7 !important;
}

.message.bot ul, .message.bot ol {
    margin: 12px 0 !important;
    padding-left: 24px !important;
    color: #cbd5e1 !important;
}

.message.bot li {
    margin: 8px 0 !important;
    line-height: 1.7 !important;
}

.message.bot strong { color: #f1f5f9 !important; font-weight: 600 !important; }
.message.bot code { background: #1e293b !important; color: #f87171 !important; padding: 2px 6px !important; border-radius: 4px !important; }
.message.bot hr { border: none !important; border-top: 2px solid #475569 !important; margin: 20px 0 !important; }

textarea {
    border: 2px solid #475569 !important;
    border-radius: 12px !important;
    padding: 14px 18px !important;
    font-size: 15px !important;
    color: #e2e8f0 !important;
    background: #1e293b !important;
}

textarea:focus {
    border-color: #3b82f6 !important;
    box-shadow: 0 0 0 4px rgba(59, 130, 246, 0.2) !important;
}

button {
    font-weight: 600 !important;
    transition: all 0.2s ease !important;
    border-radius: 10px !important;
}

.primary-btn {
    background: linear-gradient(135deg, #3b82f6 0%, #2563eb 100%) !important;
    color: white !important;
    border: none !important;
    padding: 12px 28px !important;
    font-size: 15px !important;
    box-shadow: 0 2px 8px rgba(59, 130, 246, 0.3) !important;
}

.primary-btn:hover {
    transform: translateY(-2px) !important;
    box-shadow: 0 4px 12px rgba(59, 130, 246, 0.4) !important;
}

.secondary-btn {
    background: #1e293b !important;
    color: #cbd5e1 !important;
    border: 2px solid #475569 !important;
    padding: 10px 24px !important;
}

.secondary-btn:hover {
    border-color: #3b82f6 !important;
    color: #60a5fa !important;
    background: #334155 !important;
}

.example-btn {
    background: linear-gradient(135deg, #1e293b 0%, #334155 100%) !important;
    border: 2px solid #475569 !important;
    border-radius: 10px !important;
    padding: 14px 18px !important;
    margin: 8px 0 !important;
    text-align: left !important;
    color: #cbd5e1 !important;
    font-size: 14px !important;
    font-weight: 500 !important;
    transition: all 0.2s ease !important;
    box-shadow: 0 2px 4px rgba(0,0,0,0.3) !important;
}

.example-btn:hover {
    border-color: #3b82f6 !important;
    background: linear-gradient(135deg, #334155 0%, #475569 100%) !important;
    transform: translateX(6px) !important;
    box-shadow: 0 4px 12px rgba(59, 130, 246, 0.3) !important;
    color: #93c5fd !important;
}

.mode-selector {
    background: linear-gradient(135deg, #1e293b 0%, #334155 100%) !important;
    padding: 20px !important;
    border-radius: 12px !important;
    border: 2px solid #3b82f6 !important;
    box-shadow: 0 4px 12px rgba(59, 130, 246, 0.2) !important;
    margin-bottom: 20px !important;
}

input[type="radio"] {
    width: 18px !important;
    height: 18px !important;
    margin-right: 10px !important;
}

label {
    font-weight: 600 !important;
    color: #cbd5e1 !important;
    font-size: 14px !important;
    cursor: pointer !important;
}

@keyframes wave {
    0%, 100% { transform: translateY(0px) rotate(0deg); }
    25% { transform: translateY(-5px) rotate(2deg); }
    75% { transform: translateY(-5px) rotate(-2deg); }
}

.flag-wave {
    animation: wave 3s ease-in-out infinite;
    display: inline-block;
}
"""

class SimpleWWIIInterface:
    
    def __init__(self):
        self.qa_system = None
        self.initialized = False
    
    def initialize_system(self):
        if not self.initialized:
            self.qa_system = WWIIQASystem()
            self.initialized = True
    
    def process_message(self, message: str, history: List[Tuple[str, str]], mode: str) -> Tuple[str, List[Tuple[str, str]]]:
        if not message.strip():
            return "", history
        
        self.initialize_system()
        
        try:
            if mode == "RAG Only":
                result = self.qa_system.answer_with_rag(message)
                result['routing'] = 'RAG_ONLY (Manual)'
            elif mode == "Gemini Only":
                result = self.qa_system.answer_with_gemini(message)
                result['routing'] = 'GEMINI_ONLY (Manual)'
            else:
                result = self.qa_system.answer_query(message)
            
            response = self.format_response(result)
            history.append((message, response))
            self.log_interaction(message, result)
            return "", history
            
        except Exception as e:
            error_msg = f"⚠️ **Error:** {str(e)}"
            history.append((message, error_msg))
            return "", history
    
    def format_response(self, result: dict) -> str:
        if not result.get("success", False):
            return f"⚠️ **Error:** {result.get('answer', 'Unknown error')}"
        
        answer = result['answer']
        
        method_icons = {
            "RAG": "📚 Documents",
            "GEMINI_ONLY": "🤖 AI Knowledge",
            "TOOLS": "🔧 Calculator", 
            "RAG_AND_TOOLS": "📚🔧 Combined"
        }
        
        method = result.get('method', 'UNKNOWN')
        method_text = method_icons.get(method, "❓ Unknown")
        
        formatted = f"{answer}\n\n---\n\n**⚙️ Method:** {method_text}"
        
        if result.get('context_chunks'):
            formatted += f" | **Sources:** {result['context_chunks']} chunks"
        
        if result.get('routing'):
            formatted += f"\n**Routing:** {result['routing']}"
        
        return formatted
    
    def log_interaction(self, query: str, result: dict):
        try:
            log_entry = {
                "timestamp": datetime.now().isoformat(),
                "query": query,
                "method": result.get('method'),
                "success": result.get('success', False)
            }
            os.makedirs("logs", exist_ok=True)
            with open("logs/interactions.jsonl", "a") as f:
                f.write(json.dumps(log_entry) + "\n")
        except:
            pass
    
    def clear_history(self) -> List[Tuple[str, str]]:
        return []

def create_interface():
    
    interface = SimpleWWIIInterface()
    
    with gr.Blocks(
        title="WWII Historical QA System",
        theme=gr.themes.Soft(primary_hue="blue", secondary_hue="slate", neutral_hue="slate").set(
            body_background_fill="#0f172a",
            background_fill_primary="#1e293b",
            background_fill_secondary="#334155",
            block_background_fill="#1e293b",
            input_background_fill="#1e293b",
        ),
        css=custom_css
    ) as demo:
        
        # Beautiful header
        gr.HTML("""
        <div style="padding: 60px 24px; background: linear-gradient(135deg, #1e40af 0%, #3b82f6 30%, #ef4444 70%, #991b1b 100%); border-radius: 24px; color: white; margin-bottom: 32px; box-shadow: 0 10px 30px rgba(0,0,0,0.5); position: relative; overflow: hidden;">
            
            <div style="position: absolute; top: 0; left: 0; right: 0; bottom: 0; background: radial-gradient(circle at 30% 50%, rgba(255,255,255,0.1) 0%, transparent 50%); pointer-events: none;"></div>
            
            <!-- Allied FLAGS -->
            <div style="position: absolute; left: 50px; top: 50%; transform: translateY(-50%); display: flex; gap: 20px;">
                <div class="flag-wave" style="font-size: 72px; filter: drop-shadow(0 4px 12px rgba(0,0,0,0.5));">🇺🇸</div>
                <div class="flag-wave" style="font-size: 72px; filter: drop-shadow(0 4px 12px rgba(0,0,0,0.5)); animation-delay: 0.3s;">🇬🇧</div>
                <div class="flag-wave" style="font-size: 72px; filter: drop-shadow(0 4px 12px rgba(0,0,0,0.5)); animation-delay: 0.6s;">🇷🇺</div>
                <div class="flag-wave" style="font-size: 72px; filter: drop-shadow(0 4px 12px rgba(0,0,0,0.5)); animation-delay: 0.9s;">🇫🇷</div>
            </div>
            
            <!-- Axis FLAGS -->
            <div style="position: absolute; right: 50px; top: 50%; transform: translateY(-50%); display: flex; gap: 20px;">
                <div class="flag-wave" style="font-size: 72px; filter: drop-shadow(0 4px 12px rgba(0,0,0,0.5)); animation-delay: 0.2s;">🇩🇪</div>
                <div class="flag-wave" style="font-size: 72px; filter: drop-shadow(0 4px 12px rgba(0,0,0,0.5)); animation-delay: 0.5s;">🇯🇵</div>
                <div class="flag-wave" style="font-size: 72px; filter: drop-shadow(0 4px 12px rgba(0,0,0,0.5)); animation-delay: 0.8s;">🇮🇹</div>
            </div>
            
            <!-- Center -->
            <div style="text-align: center; padding: 0 350px; position: relative; z-index: 1;">
                <h1 style="font-size: 44px; font-weight: 800; margin: 0 0 20px 0; color: white; letter-spacing: -1px; text-shadow: 0 2px 8px rgba(0,0,0,0.3);">
                    World War II Historical QA System
                </h1>
                <p style="font-size: 18px; margin: 0; opacity: 0.95; font-weight: 500;">
                    Powered by Google Gemini AI • Advanced RAG • Smart Tools
                </p>
            </div>
            
            <div style="position: absolute; bottom: 24px; left: 50%; transform: translateX(-50%); display: flex; gap: 80px; font-size: 14px; opacity: 0.85; font-weight: 600;">
                <span>← Allied Powers</span>
                <span>Axis Powers →</span>
            </div>
        </div>
        """)
        
        # Main layout
        with gr.Row():
            # Chat area
            with gr.Column(scale=7):
                with gr.Group(elem_classes=["chatbot-container"]):
                    chatbot = gr.Chatbot(
                        height=600,
                        label="",
                        show_label=False,
                        bubble_full_width=False,
                        elem_classes=["chatbot"]
                    )
                
                with gr.Row():
                    msg_box = gr.Textbox(
                        placeholder="Ask about WWII events, dates, battles, leaders, or calculations...",
                        label="",
                        show_label=False,
                        lines=2,
                        scale=5
                    )
                    send_btn = gr.Button("Send 🚀", variant="primary", elem_classes=["primary-btn"], scale=1)
                
                clear_btn = gr.Button("🗑️ Clear Chat", elem_classes=["secondary-btn"])
            
            # Sidebar
            with gr.Column(scale=3):
                # Mode selector
                with gr.Group(elem_classes=["mode-selector"]):
                    gr.HTML("""
                    <div style="text-align: center; margin-bottom: 12px;">
                        <h3 style="color: #60a5fa; margin: 0; font-size: 18px; font-weight: 700;">🎯 Processing Mode</h3>
                        <p style="color: #94a3b8; font-size: 13px; margin: 4px 0 0 0;">Choose how to answer</p>
                    </div>
                    """)
                    
                    mode_selector = gr.Radio(
                        choices=["Auto Select", "RAG Only", "Gemini Only"],
                        value="Auto Select",
                        label="",
                        show_label=False
                    )
                
                # Example buttons
                gr.HTML("""
                <div style="margin-top: 24px; text-align: center;">
                    <h3 style="color: #e2e8f0; margin: 0 0 16px 0; font-size: 18px; font-weight: 700;">💡 Quick Questions</h3>
                </div>
                """)
                
                ex1 = gr.Button("When did World War II begin?", elem_classes=["example-btn"])
                ex2 = gr.Button("Explain the causes of WWII", elem_classes=["example-btn"])
                ex3 = gr.Button("How long did Battle of Stalingrad last?", elem_classes=["example-btn"])
                ex4 = gr.Button("Who were the main Allied leaders?", elem_classes=["example-btn"])
        
        # Footer
        gr.HTML("""
        <div style="margin-top: 24px; padding: 20px; background: #1e293b; border-radius: 12px; text-align: center; border: 1px solid #334155;">
            <p style="color: #94a3b8; font-size: 13px; margin: 0;">
                <strong style="color: #e2e8f0;">KIT719 Project 2</strong> • University of Tasmania
            </p>
        </div>
        """)
        
        # Hidden textboxes for button outputs (not visible to user)
        hidden1 = gr.Textbox(visible=False)
        hidden2 = gr.Textbox(visible=False)
        hidden3 = gr.Textbox(visible=False)
        hidden4 = gr.Textbox(visible=False)
        
        # Event handlers
        send_btn.click(
            fn=interface.process_message,
            inputs=[msg_box, chatbot, mode_selector],
            outputs=[msg_box, chatbot]
        )
        
        msg_box.submit(
            fn=interface.process_message,
            inputs=[msg_box, chatbot, mode_selector],
            outputs=[msg_box, chatbot]
        )
        
        clear_btn.click(fn=interface.clear_history, outputs=[chatbot])
        
        # Example handlers with hidden outputs
        ex1.click(lambda: ("When did World War II begin?", ""), outputs=[msg_box, hidden1])
        ex2.click(lambda: ("Explain the causes of WWII", ""), outputs=[msg_box, hidden2])
        ex3.click(lambda: ("How long did the Battle of Stalingrad last?", ""), outputs=[msg_box, hidden3])
        ex4.click(lambda: ("Who were the main Allied leaders?", ""), outputs=[msg_box, hidden4])
    
    return demo

def main():
    print("🚀 Starting WWII QA System...")
    demo = create_interface()
    
    print("\n" + "="*60)
    print("🎖️  WWII HISTORICAL QA SYSTEM - DARK MODE")
    print("="*60)
    print("✨ Polished UI | Flag Emojis | Dark Theme")
    print("🤖 Google Gemini AI")
    print("📚 Advanced RAG")
    print("="*60)
    print("🌐 http://127.0.0.1:7860")
    print("="*60)
    
    demo.launch(
        server_name="127.0.0.1",
        server_port=7860,
        share=False,
        show_error=True
    )

if __name__ == "__main__":
    main()