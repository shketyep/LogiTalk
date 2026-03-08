from customtkinter import *
from PIL import Image
from socket import socket, AF_INET, SOCK_STREAM
from tkinter import filedialog 
import io 
import threading
import base64 
set_widget_scaling(0.5)
class MainWindow(CTk):
    def __init__(self):
        super().__init__()
        self.geometry("400x300")
        self.minsize(400,300)

        self.title("LogiTalk")
        main_font = ("Helvetica", 20, "bold")
        self.user_name = "username"
        
        self.frame = CTkFrame(self, width=200, height=self.winfo_height())
        self.frame.pack_propagate(False)
        self.frame.configure(width=0)
        self.frame.place(x=0,y=0)
        self.frame_width = 0
        self.is_frame_opened = False
        #self.lbl = CTkLabel(self.frame, text="Ваше ім'я")
        #self.lbl.pack(pady=30)
        self.frame_margin = 40
        self.ent = CTkEntry(self.frame, placeholder_text="Введіть ваш нік")
        self.ent.place(x=40,y=80)
        self.save_name = CTkButton(self.frame, text="save", command=self.change_name)
        self.save_name.place(x=40, y=120)

        self.mode = CTkOptionMenu(self.frame, values = ["темна", "світла"], command=self.change_mode)
        self.mode.pack(side="bottom", pady=20)
        self.current_mode = None

        self.btn = CTkButton(self, text="▶", width =30, command=self.toggle_frame)
        self.btn.place(x=0,y=0)

        self.menu_show_speed = 20

        self.chat = CTkScrollableFrame(self)
        self.chat.place(x=0, y=30)

        self.message = CTkEntry(self, placeholder_text="Введіть повідомлення", height=40)
        self.message.place(x=0,y=250)

        self.send = CTkButton(self, text="▶", width=50, height=40, command=self.send_message)
        self.send.place(x=200, y=250)
        

        self.open_image_button = CTkButton(self, text="📂", width=50, height=40, command=self.open_image)
        self.open_image_button.place(x=0,y=0)
        self.adaptive()

        try:
            self.sock = socket(AF_INET, SOCK_STREAM)
            self.sock.connect(("5.tcp.eu.ngrok.io", 18809))
            hello = f"TEXT@{self.user_name}@[SYSTEM] {self.user_name} Приєднався(лась) до чату!\n "
            self.sock.send(hello.encode("utf-8"))
            threading.Thread(target = self.recv_message, daemon= True).start()
        except Exception as e:
            self.add_message(f"Не вдалось підключитись до сервера: {e}")

    def change_mode(self, value):
        if value == "темна":
            set_appearance_mode("dark")
        else:
            set_appearance_mode("light")
            
    def toggle_frame(self):
        if self.is_frame_opened:
            self.is_frame_opened = False
            self.close_frame()
        else:
            self.is_frame_opened = True
            self.open_frame()

    def open_frame(self):
        if self.frame_width<=200:
            self.frame_width += self.menu_show_speed
            self.frame.configure(width=self.frame_width , height= self.winfo_height())
        
            if self.frame_width >=30:
                self.btn.configure(width = self.frame_width, text="▶")
            self.frame_margin = 5
        if self.is_frame_opened:
            self.after(1, self.open_frame)

    def close_frame(self):
        if self.frame_width>=0:
            self.frame_width -= self.menu_show_speed
            self.frame.configure(width=self.frame_width)
        
            if self.frame_width >=30:
                self.btn.configure(width = self.frame_width, text="▶")
            self.frame_margin = 40
        if not self.is_frame_opened:
            self.after(1, self.close_frame)

    def adaptive(self):
        chat_width = self.winfo_width()-self.frame.winfo_width()
        chat_height = self.winfo_height()-self.message.winfo_height()-10

        self.chat.configure(width = chat_width, height = chat_height)
        self.chat.place(x=self.frame.winfo_width()+self.frame_margin, y= 5)

        message_width = self.winfo_width()-self.frame.winfo_width()-self.send.winfo_width()-40
        self.message.configure(width = message_width)
        self.message.place(x=self.frame.winfo_width(), y= self.winfo_height() - self.send.winfo_height())

        self.frame.configure(height=self.winfo_height())

        send_x = self.winfo_width() - self.send.winfo_width()
        send_y = self.winfo_height() - self.send.winfo_height()
        self.send.place(x=send_x, y=send_y)
        self.open_image_button.place(x=self.winfo_width()-105, y=self.send.winfo_y())
        self.after(10, self.adaptive)

    def recv_message(self):
        buffer = ""
        while True:
            try:
                chunk = self.sock.recv(4096)
                if not chunk:
                    break
                buffer += chunk.decode('utf-8', errors='ignore')

                while "\n" in buffer:
                    line, buffer = buffer.split("\n", 1)
                    self.handle_line(line.strip())
            except:
                break
        self.sock.close()

    def add_message(self, message, img=None):
        message_frame = CTkFrame(self.chat, fg_color='grey')
        message_frame.pack(pady=5, anchor="w")
        message_frame_size = self.winfo_width() - self.frame.winfo_width()-40
        if not img:
            CTkLabel(message_frame, text=message, wraplength=message_frame_size, text_color="white", justify="left").pack(padx=10,pady=5)
        else:
            CTkLabel(message_frame, text=message, wraplength=message_frame_size, text_color="white", justify="left", image=img, compound="top").pack(padx=10,pady=5)

    def send_message(self):
        message= self.message.get()
        if message:
            self.add_message(f"{self.user_name}: {message}")
            data = f"TEXT@{self.user_name}@{message}\n"
            try:
                self.sock.sendall(data.encode())
            except:
                pass
        self.message.delete(0, END)

    def handle_line(self, line):
        if not line:
            return
        parts = line.split("@", 3)
        msg_type= parts[0]

        if msg_type == "TEXT":
            if len(parts) >= 3:
                author = parts[1]
                message = parts[2]
                self.add_message(f"{author}: {message}")
        elif msg_type =="IMAGE":
            if len(parts) >= 4:
                author = parts[1]
                filename = parts[2]
                b64_img = parts[3]
                try:
                    img_data = base64.b64decode(b64_img)
                    pil_img=Image.open(io.BytesIO(img_data))
                    ctk_img = CTkImage(pil_img, size=(300,300))
                    self.add_message(f"{author} {filename}", img=ctk_img)
                except Exception as e:
                    self.add_message(f"Помилка зображення: {e}")
        else:
            self.add_message(line)
    def open_image(self):
        file_name = filedialog.askopenfilename()
        if not file_name:
            return
        try:
            with open(file_name, "rb") as file:
                img = file.read()
            b64= base64.b64encode(img).decode()
            short_name = os.path.basename(file_name)
            data = f"IMAGE@{self.user_name}@{short_name}@{b64}\n"
            self.sock.sendall(data.encode())
            self.add_message("", CTkImage(light_image=Image.open(file_name), size=(300,300)))
        except Exception as e:
            self.add_message(f"Не вдалось надіслати зображення {e}")
    def change_name(self):
        new_name = self.ent.get().strip()
        if new_name:
            self.user_name = new_name
            self.add_message(f"Ваш новий нік: {self.user_name}")
    


main_w = MainWindow()
main_w.mainloop()