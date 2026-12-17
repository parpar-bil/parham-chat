
# ============================================================
# PARHAM CHAT - Persian Ready Mobile Client
# Profiles + Avatars + Live Online Status
# Windows | Kivy | FastAPI
# ============================================================

import os
import json
import time
import threading
import requests
import websocket
import arabic_reshaper

from datetime import datetime
from bidi.algorithm import get_display

from kivy.app import App
from kivy.lang import Builder
from kivy.clock import Clock
from kivy.metrics import dp
from kivy.core.text import LabelBase
from kivy.core.window import Window
from kivy.graphics import Color, RoundedRectangle
from kivy.uix.screenmanager import ScreenManager, Screen
from kivy.uix.popup import Popup
from kivy.uix.label import Label
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.textinput import TextInput
from kivy.uix.filechooser import FileChooserIconView
from kivy.uix.widget import Widget
from kivy.uix.image import AsyncImage
from kivy.uix.behaviors import ButtonBehavior


# ============================================================
# CONFIGURATION
# ============================================================

API_BASE = "http://45.135.242.107:8000"

TOKEN = ""
ME = None
ACTIVE_USER = None

MAX_UPLOAD_SIZE = 5 * 1024 * 1024

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

FONT_PATH = os.path.join(
    BASE_DIR, "fonts", "Vazirmatn-Regular.ttf"
)

if os.path.isfile(FONT_PATH):
    LabelBase.register(
        name="Persian",
        fn_regular=FONT_PATH,
        fn_bold=FONT_PATH
    )
    FONT = "Persian"
else:
    FONT = "Roboto"

COLORS = {
    "background": (0.08, 0.10, 0.12, 1),
    "header": (0.07, 0.09, 0.11, 1),
    "sent": (0.09, 0.42, 0.27, 1),
    "received": (0.14, 0.35, 0.51, 1),
    "white": (1, 1, 1, 1),
    "muted": (0.78, 0.84, 0.89, 1),
    "input": (0.15, 0.17, 0.19, 1),
    "blue": (0.12, 0.48, 0.82, 1),
}


# ============================================================
# PERSIAN TEXT
# ============================================================

def fa(text):
    text = str(text or "")
    try:
        return get_display(arabic_reshaper.reshape(text))
    except Exception:
        return text


# ============================================================
# USER CARD
# ============================================================

class UserCard(ButtonBehavior, BoxLayout):

    def __init__(self, app, user, **kwargs):
        super().__init__(
            orientation="horizontal",
            size_hint_y=None,
            height=dp(82),
            padding=dp(10),
            spacing=dp(12),
            **kwargs
        )

        self.app = app
        self.user = user

        with self.canvas.before:
            Color(0.12, 0.15, 0.18, 1)
            self.bg = RoundedRectangle(
                pos=self.pos,
                size=self.size,
                radius=[dp(14)]
            )

        self.bind(
            pos=self.update_bg,
            size=self.update_bg
        )

        avatar = self.app.avatar_widget(
            user.get("avatar", ""),
            user.get("display_name", "?"),
            size=dp(54)
        )

        self.add_widget(avatar)

        details = BoxLayout(
            orientation="vertical",
            spacing=dp(3)
        )

        name = Label(
            text=fa(user.get("display_name", "کاربر")),
            font_name=FONT,
            font_size=dp(15),
            bold=True,
            color=(1, 1, 1, 1),
            halign="right",
            valign="middle"
        )
        name.bind(size=lambda obj, val: setattr(obj, "text_size", val))

        username = Label(
            text="@" + str(user.get("username", "")),
            font_name=FONT,
            font_size=dp(11),
            color=(0.68, 0.74, 0.80, 1),
            halign="right",
            valign="middle"
        )
        username.bind(size=lambda obj, val: setattr(obj, "text_size", val))

        status = Label(
            text=fa(
                "● آنلاین" if user.get("is_online")
                else "● آفلاین"
            ),
            font_name=FONT,
            font_size=dp(11),
            color=(
                (0.25, 0.85, 0.48, 1)
                if user.get("is_online")
                else (0.55, 0.59, 0.63, 1)
            ),
            halign="right"
        )

        details.add_widget(name)
        details.add_widget(username)
        details.add_widget(status)

        self.add_widget(details)

        arrow = Label(
            text="‹",
            font_size=dp(25),
            color=(0.65, 0.72, 0.80, 1),
            size_hint_x=None,
            width=dp(22)
        )
        self.add_widget(arrow)

    def update_bg(self, instance, value):
        self.bg.pos = instance.pos
        self.bg.size = instance.size

    def on_release(self):
        self.app.open_chat(self.user)


# ============================================================
# KV DESIGN
# ============================================================

KV = r"""
#:import dp kivy.metrics.dp

<Label>:
    font_name: app.font_name

<Button>:
    font_name: app.font_name

<TextInput>:
    font_name: app.font_name
    halign: 'right'
    foreground_color: (0.08, 0.13, 0.2, 1)
    cursor_color: (0.12, 0.48, 0.82, 1)


<LoginScreen>:
    name: 'login'

    BoxLayout:
        orientation: 'vertical'
        padding: dp(25)
        spacing: dp(13)

        canvas.before:
            Color:
                rgba: (0.96, 0.97, 0.98, 1)
            Rectangle:
                pos: self.pos
                size: self.size

        Widget:
            size_hint_y: .15

        Label:
            text: 'PARHAM CHAT'
            font_size: '30sp'
            bold: True
            color: (0.08, 0.16, 0.25, 1)
            size_hint_y: None
            height: dp(55)

        Label:
            text: app.fa('ارتباط خصوصی، ساده و سریع')
            color: (0.3, 0.38, 0.48, 1)
            size_hint_y: None
            height: dp(35)

        TextInput:
            id: username
            hint_text: app.fa('نام کاربری')
            multiline: False
            size_hint_y: None
            height: dp(50)

        TextInput:
            id: display
            hint_text: app.fa('نام نمایشی')
            multiline: False
            size_hint_y: None
            height: dp(50)

        TextInput:
            id: password
            hint_text: app.fa('رمز عبور')
            password: True
            multiline: False
            size_hint_y: None
            height: dp(50)

        Button:
            text: app.fa('ورود')
            size_hint_y: None
            height: dp(48)
            background_normal: ''
            background_color: (0.12, 0.48, 0.82, 1)
            on_release: app.login()

        Button:
            text: app.fa('ساخت حساب جدید')
            size_hint_y: None
            height: dp(48)
            background_normal: ''
            background_color: (0.12, 0.62, 0.42, 1)
            on_release: app.register()

        Label:
            id: status
            text: app.fa('حداکثر ظرفیت: ۲۰ کاربر')
            color: (0.4, 0.45, 0.5, 1)
            size_hint_y: None
            height: dp(35)

        Widget:
            size_hint_y: .15


<HomeScreen>:
    name: 'home'

    BoxLayout:
        orientation: 'vertical'

        canvas.before:
            Color:
                rgba: (0.08, 0.10, 0.12, 1)
            Rectangle:
                pos: self.pos
                size: self.size

        BoxLayout:
            size_hint_y: None
            height: dp(68)
            padding: dp(12)
            spacing: dp(8)

            canvas.before:
                Color:
                    rgba: (0.07, 0.09, 0.11, 1)
                Rectangle:
                    pos: self.pos
                    size: self.size

            Label:
                text: 'PARHAM CHAT'
                bold: True
                font_size: '20sp'
                color: (1, 1, 1, 1)

            Button:
                text: app.fa('پروفایل من')
                size_hint_x: None
                width: dp(105)
                background_normal: ''
                background_color: (0.12, 0.48, 0.82, 1)
                on_release: app.edit_profile()

        BoxLayout:
            size_hint_y: None
            height: dp(80)
            padding: dp(12)
            spacing: dp(10)

            AsyncImage:
                id: my_avatar
                size_hint: None, None
                size: dp(55), dp(55)

            BoxLayout:
                orientation: 'vertical'

                Label:
                    id: my_name
                    text: ''
                    color: (1, 1, 1, 1)
                    bold: True
                    halign: 'right'

                Label:
                    text: app.fa('حساب کاربری شما')
                    color: (0.65, 0.72, 0.78, 1)
                    font_size: '11sp'
                    halign: 'right'

        Label:
            text: app.fa('گفتگوها  •  CHATS')
            color: (1, 1, 1, 1)
            bold: True
            size_hint_y: None
            height: dp(42)

        ScrollView:
            do_scroll_x: False
            GridLayout:
                id: users_list
                cols: 1
                spacing: dp(9)
                padding: dp(12)
                size_hint_y: None
                height: self.minimum_height

        Label:
            text: 'PARHAM • PRIVATE MESSENGER'
            color: (0.5, 0.56, 0.63, 1)
            size_hint_y: None
            height: dp(34)


<ChatScreen>:
    name: 'chat'

    BoxLayout:
        orientation: 'vertical'

        canvas.before:
            Color:
                rgba: (0.08, 0.10, 0.12, 1)
            Rectangle:
                pos: self.pos
                size: self.size

        BoxLayout:
            size_hint_y: None
            height: dp(58)
            padding: dp(8)
            spacing: dp(8)

            canvas.before:
                Color:
                    rgba: (0.07, 0.09, 0.11, 1)
                Rectangle:
                    pos: self.pos
                    size: self.size

            Button:
                text: '‹'
                size_hint_x: None
                width: dp(42)
                background_normal: ''
                background_color: (0.12, 0.14, 0.16, 1)
                on_release: app.go_home()

            Label:
                id: chat_title
                text: 'PARHAM CHAT'
                color: (1, 1, 1, 1)
                bold: True

            Button:
                text: '+'
                size_hint_x: None
                width: dp(48)
                background_normal: ''
                background_color: (0.12, 0.48, 0.82, 1)
                on_release: app.choose_media()

        ScrollView:
            id: chat_scroll
            do_scroll_x: False
            bar_width: dp(3)
            scroll_type: ['bars', 'content']

            GridLayout:
                id: messages
                cols: 1
                spacing: dp(8)
                padding: dp(10)
                size_hint_y: None
                height: self.minimum_height

        BoxLayout:
            size_hint_y: None
            height: dp(64)
            padding: dp(8)
            spacing: dp(7)

            canvas.before:
                Color:
                    rgba: (0.07, 0.09, 0.11, 1)
                Rectangle:
                    pos: self.pos
                    size: self.size

            TextInput:
                id: message_input
                hint_text: app.fa('پیام خود را بنویسید...')
                multiline: False
                size_hint_y: None
                height: dp(46)
                background_normal: ''
                background_active: ''
                background_color: (0.15, 0.17, 0.19, 1)
                foreground_color: (1, 1, 1, 1)
                hint_text_color: (0.65, 0.69, 0.72, 1)
                padding: dp(12)
                on_text_validate: app.send_message()

            Button:
                text: '➤'
                size_hint_x: None
                width: dp(54)
                background_normal: ''
                background_color: (0.12, 0.48, 0.82, 1)
                on_release: app.send_message()
"""


# ============================================================
# SCREENS
# ============================================================

class LoginScreen(Screen):
    pass


class HomeScreen(Screen):
    pass


class ChatScreen(Screen):
    pass


# ============================================================
# MAIN APPLICATION
# ============================================================

class NovaApp(App):

    @property
    def font_name(self):
        return FONT

    def fa(self, text):
        return fa(text)

    def build(self):
        self.title = "PARHAM CHAT"
        Window.clearcolor = COLORS["background"]

        Builder.load_string(KV)

        self.sm = ScreenManager()
        self.sm.add_widget(LoginScreen())
        self.sm.add_widget(HomeScreen())
        self.sm.add_widget(ChatScreen())

        return self.sm

    # ========================================================
    # API
    # ========================================================

    def request(self, method, path, **kwargs):
        headers = kwargs.pop("headers", {}).copy()

        if TOKEN:
            headers["Authorization"] = "Bearer " + TOKEN

        return requests.request(
            method,
            API_BASE + path,
            headers=headers,
            timeout=15,
            **kwargs
        )

    def avatar_url(self, avatar):
        if not avatar:
            return ""

        if avatar.startswith("http://") or avatar.startswith("https://"):
            return avatar

        if not avatar.startswith("/"):
            avatar = "/" + avatar

        return API_BASE + avatar

    def avatar_widget(self, avatar, display_name, size=dp(55)):
        url = self.avatar_url(avatar)

        if url:
            return AsyncImage(
                source=url,
                size_hint=(None, None),
                size=(size, size)
            )

        fallback = Label(
            text=fa(str(display_name or "?")[:1]),
            font_name=FONT,
            font_size=size * 0.42,
            bold=True,
            color=(1, 1, 1, 1),
            size_hint=(None, None),
            size=(size, size)
        )

        with fallback.canvas.before:
            Color(0.12, 0.35, 0.55, 1)
            fallback.bg = RoundedRectangle(
                pos=fallback.pos,
                size=fallback.size,
                radius=[size / 2]
            )

        fallback.bind(
            pos=lambda obj, val: setattr(obj.bg, "pos", val),
            size=lambda obj, val: setattr(obj.bg, "size", val)
        )

        return fallback

    # ========================================================
    # STATUS
    # ========================================================

    def set_status(self, message):
        self.sm.get_screen("login").ids.status.text = fa(message)

    # ========================================================
    # LOGIN / REGISTER
    # ========================================================

    def login(self):
        threading.Thread(
            target=self._auth,
            args=("login",),
            daemon=True
        ).start()

    def register(self):
        threading.Thread(
            target=self._auth,
            args=("register",),
            daemon=True
        ).start()

    def _auth(self, mode):
        global TOKEN, ME

        screen = self.sm.get_screen("login")

        data = {
            "username": screen.ids.username.text.strip(),
            "password": screen.ids.password.text
        }

        if mode == "register":
            data["display_name"] = (
                screen.ids.display.text.strip()
                or data["username"]
            )

        try:
            response = self.request(
                "POST",
                "/" + mode,
                json=data
            )
            response.raise_for_status()

            result = response.json()
            TOKEN = result["token"]
            ME = result["user"]

            Clock.schedule_once(
                lambda dt: self.open_home(),
                0
            )

            threading.Thread(
                target=self.socket_loop,
                daemon=True
            ).start()

        except Exception as error:
            message = "خطا در اتصال یا اطلاعات ورود"

            try:
                message = response.json().get("detail", message)
            except Exception:
                pass

            Clock.schedule_once(
                lambda dt, m=message: self.set_status(m),
                0
            )

    # ========================================================
    # HOME / USER LIST
    # ========================================================

    def open_home(self):
        self.sm.current = "home"
        self.update_my_profile_display()
        self.load_users()

    def update_my_profile_display(self):
        if not ME:
            return

        home = self.sm.get_screen("home")

        home.ids.my_name.text = fa(
            ME.get("display_name", "")
        )

        home.ids.my_avatar.source = self.avatar_url(
            ME.get("avatar", "")
        )

    def load_users(self):
        threading.Thread(
            target=self._load_users_worker,
            daemon=True
        ).start()

    def _load_users_worker(self):
        try:
            response = self.request("GET", "/users")
            response.raise_for_status()
            rows = response.json()

            Clock.schedule_once(
                lambda dt, data=rows: self.render_users(data),
                0
            )

        except Exception:
            Clock.schedule_once(
                lambda dt: self.toast("دریافت فهرست کاربران ناموفق بود"),
                0
            )

    def render_users(self, rows):
        box = self.sm.get_screen("home").ids.users_list
        box.clear_widgets()

        for user in rows:
            box.add_widget(UserCard(self, user))

    def update_user_presence(self, user_id, is_online):
        home = self.sm.get_screen("home")

        for card in list(home.ids.users_list.children):
            if isinstance(card, UserCard):
                if card.user.get("id") == user_id:
                    card.user["is_online"] = is_online

        if self.sm.current == "home":
            self.load_users()

        if ACTIVE_USER and ACTIVE_USER.get("id") == user_id:
            label = "آنلاین" if is_online else "آفلاین"
            self.sm.get_screen("chat").ids.chat_title.text = fa(
                ACTIVE_USER.get("display_name", "") + " • " + label
            )

    # ========================================================
    # CHAT
    # ========================================================

    def open_chat(self, user):
        global ACTIVE_USER

        ACTIVE_USER = user

        screen = self.sm.get_screen("chat")

        status = "آنلاین" if user.get("is_online") else "آفلاین"

        screen.ids.chat_title.text = fa(
            user.get("display_name", "کاربر") + " • " + status
        )

        screen.ids.messages.clear_widgets()
        self.sm.current = "chat"

        threading.Thread(
            target=self.load_history,
            args=(user["id"],),
            daemon=True
        ).start()

    def load_history(self, other_id):
        try:
            response = self.request(
                "GET",
                f"/messages/{other_id}"
            )
            response.raise_for_status()
            rows = response.json()

            Clock.schedule_once(
                lambda dt, data=rows, uid=other_id:
                self.render_messages(data, uid),
                0
            )

        except Exception:
            Clock.schedule_once(
                lambda dt: self.toast("دریافت پیام‌ها ناموفق بود"),
                0
            )

    def render_messages(self, rows, other_id):
        if not ACTIVE_USER or ACTIVE_USER.get("id") != other_id:
            return

        box = self.sm.get_screen("chat").ids.messages
        box.clear_widgets()

        for message in rows:
            self.add_message_bubble(message, scroll=False)

        Clock.schedule_once(
            lambda dt: setattr(
                self.sm.get_screen("chat").ids.chat_scroll,
                "scroll_y",
                0
            ),
            0.15
        )

    # ========================================================
    # MESSAGE TIME
    # ========================================================

    def message_time(self, message):
        value = message.get("created_at")

        try:
            if isinstance(value, (int, float)):
                return datetime.fromtimestamp(value).strftime("%H:%M")

            if isinstance(value, str):
                if value.isdigit():
                    return datetime.fromtimestamp(
                        int(value)
                    ).strftime("%H:%M")

                parsed = datetime.fromisoformat(
                    value.replace("Z", "+00:00")
                )

                return parsed.astimezone().strftime("%H:%M")

        except Exception:
            pass

        return datetime.now().strftime("%H:%M")

    # ========================================================
    # MESSAGE BUBBLES
    # ========================================================

    def add_message_bubble(self, message, scroll=True):
        if not ACTIVE_USER or not ME:
            return

        if message.get("sender_id") not in (
            ME["id"],
            ACTIVE_USER["id"]
        ):
            return

        own = message["sender_id"] == ME["id"]

        bubble_color = (
            COLORS["sent"] if own else COLORS["received"]
        )

        sender_name = (
            "شما" if own
            else ACTIVE_USER.get("display_name", "کاربر")
        )

        body = message.get("body", "")
        file_type = message.get("file_type") or message.get("kind") or "text"
        file_url = message.get("file_url") or message.get("url") or ""

        if file_type == "image":
            body_text = fa("\u0639\u06a9\u0633 \u0627\u0631\u0633\u0627\u0644 \u0634\u062f")
        elif file_type == "video":
            body_text = fa("\u0648\u06cc\u062f\u0626\u0648 \u0627\u0631\u0633\u0627\u0644 \u0634\u062f")
        else:
            body_text = fa(body)

        if file_url:
            body_text += "\\n" + file_url

        time_text = self.message_time(message)

        max_bubble_width = Window.width * 0.76
        horizontal_padding = dp(28)

        max_text_width = max(
            dp(70),
            max_bubble_width - horizontal_padding
        )

        measure = Label(
            text=body_text,
            font_name=FONT,
            font_size=dp(15),
            size_hint=(None, None),
            text_size=(None, None)
        )
        measure.texture_update()

        natural_width = measure.texture_size[0]

        text_width = min(
            max(natural_width, dp(65)),
            max_text_width
        )

        body_label = Label(
            text=body_text,
            font_name=FONT,
            font_size=dp(15),
            color=(1, 1, 1, 1),
            size_hint=(None, None),
            width=text_width,
            text_size=(text_width, None),
            halign="right" if own else "left",
            valign="middle"
        )
        body_label.texture_update()

        body_label.height = max(
            body_label.texture_size[1],
            dp(23)
        )

        sender_label = Label(
            text=fa(sender_name),
            font_name=FONT,
            font_size=dp(12),
            bold=True,
            color=(0.78, 0.92, 1, 1),
            size_hint=(None, None),
            width=text_width,
            height=dp(20),
            halign="right" if own else "left",
            valign="middle"
        )

        time_label = Label(
            text=time_text,
            font_name=FONT,
            font_size=dp(10),
            color=(0.82, 0.88, 0.91, 1),
            size_hint=(None, None),
            width=text_width,
            height=dp(17),
            halign="left" if own else "right",
            valign="middle"
        )

        vertical_padding = dp(16)
        spacing = dp(3)

        bubble_height = (
            vertical_padding
            + sender_label.height
            + body_label.height
            + time_label.height
            + spacing * 2
        )

        bubble_width = text_width + horizontal_padding

        bubble = BoxLayout(
            orientation="vertical",
            size_hint=(None, None),
            width=bubble_width,
            height=bubble_height,
            padding=(dp(14), dp(8)),
            spacing=spacing
        )

        with bubble.canvas.before:
            Color(*bubble_color)
            rect = RoundedRectangle(
                pos=bubble.pos,
                size=bubble.size,
                radius=[dp(15)]
            )

        def update_rect(instance, value):
            rect.pos = instance.pos
            rect.size = instance.size

        bubble.bind(pos=update_rect, size=update_rect)

        bubble.add_widget(sender_label)
        bubble.add_widget(body_label)
        bubble.add_widget(time_label)

        wrapper = BoxLayout(
            orientation="horizontal",
            size_hint_y=None,
            height=bubble_height + dp(8),
            spacing=dp(5)
        )

        if own:
            wrapper.add_widget(Widget())
            wrapper.add_widget(bubble)
        else:
            wrapper.add_widget(bubble)
            wrapper.add_widget(Widget())

        self.sm.get_screen("chat").ids.messages.add_widget(wrapper)

        if scroll:
            Clock.schedule_once(
                lambda dt: setattr(
                    self.sm.get_screen("chat").ids.chat_scroll,
                    "scroll_y",
                    0
                ),
                0.08
            )

    # ========================================================
    # SEND MESSAGE
    # ========================================================

    def send_message(self):
        screen = self.sm.get_screen("chat")
        body = screen.ids.message_input.text.strip()

        if not body or not ACTIVE_USER:
            return

        receiver_id = ACTIVE_USER["id"]
        screen.ids.message_input.text = ""

        def work():
            try:
                response = self.request(
                    "POST",
                    "/messages",
                    json={
                        "receiver_id": receiver_id,
                        "body": body
                    }
                )
                response.raise_for_status()

                result = response.json()
                message = result.get("data", result)

                Clock.schedule_once(
                    lambda dt, m=message:
                    self.add_message_bubble(m),
                    0
                )

            except Exception:
                Clock.schedule_once(
                    lambda dt: self.toast("ارسال پیام انجام نشد"),
                    0
                )

        threading.Thread(target=work, daemon=True).start()

    # ========================================================
    # WEBSOCKET - MESSAGES + PRESENCE
    # ========================================================

    def socket_loop(self):
        ws_url = (
            API_BASE.replace("https://", "wss://")
            .replace("http://", "ws://")
            + "/ws?token=" + TOKEN
        )

        while TOKEN:
            ws = None

            try:
                ws = websocket.create_connection(
                    ws_url,
                    timeout=25
                )

                while TOKEN:
                    try:
                        raw = ws.recv()

                        if not raw:
                            continue

                        event = json.loads(raw)

                        if event.get("type") == "message":
                            message = event["message"]

                            if (
                                ACTIVE_USER
                                and message.get("sender_id")
                                == ACTIVE_USER["id"]
                            ):
                                Clock.schedule_once(
                                    lambda dt, m=message:
                                    self.add_message_bubble(m),
                                    0
                                )

                        elif event.get("type") == "presence":
                            user_id = event.get("user_id")
                            online = event.get("is_online", False)

                            Clock.schedule_once(
                                lambda dt, uid=user_id, state=online:
                                self.update_user_presence(uid, state),
                                0
                            )

                    except websocket.WebSocketTimeoutException:
                        ws.ping()

            except Exception:
                time.sleep(4)

            finally:
                if ws:
                    try:
                        ws.close()
                    except Exception:
                        pass

    # ========================================================
    # MEDIA
    # ========================================================

    def choose_media(self):
        if not ACTIVE_USER:
            return

        chooser = FileChooserIconView(
            filters=[
                "*.png", "*.jpg", "*.jpeg",
                "*.mp4", "*.mov", "*.webm"
            ]
        )

        layout = BoxLayout(
            orientation="vertical",
            spacing=dp(8)
        )
        layout.add_widget(chooser)

        row = BoxLayout(
            size_hint_y=None,
            height=dp(48)
        )

        popup = Popup(
            title="PARHAM CHAT - Media",
            content=layout,
            size_hint=(0.94, 0.88)
        )

        receiver_id = ACTIVE_USER["id"]

        def send(*args):
            if chooser.selection:
                path = chooser.selection[0]

                threading.Thread(
                    target=self.upload_file,
                    args=(path, receiver_id),
                    daemon=True
                ).start()

                popup.dismiss()

        row.add_widget(
            Button(
                text=fa("ارسال فایل"),
                on_release=send
            )
        )
        row.add_widget(
            Button(
                text=fa("انصراف"),
                on_release=popup.dismiss
            )
        )

        layout.add_widget(row)
        popup.open()

    def upload_file(self, path, receiver_id):
        try:
            if os.path.getsize(path) > MAX_UPLOAD_SIZE:
                Clock.schedule_once(
                    lambda dt: self.toast(
                        "حجم فایل باید حداکثر ۵ مگابایت باشد"
                    ),
                    0
                )
                return

            with open(path, "rb") as file:
                response = self.request(
                    "POST",
                    "/upload",
                    params={"receiver_id": receiver_id},
                    files={
                        "file": (
                            os.path.basename(path),
                            file
                        )
                    }
                )

            response.raise_for_status()
            result = response.json()
            message = result.get("data", result)

            Clock.schedule_once(
                lambda dt, m=message:
                self.add_message_bubble(m),
                0
            )

        except Exception:
            Clock.schedule_once(
                lambda dt: self.toast("ارسال فایل ناموفق بود"),
                0
            )

    # ========================================================
    # PROFILE - EDIT DISPLAY NAME
    # ========================================================

    def edit_profile(self):
        if not ME:
            return

        field = TextInput(
            text=ME.get("display_name", ""),
            multiline=False,
            font_name=FONT,
            halign="right"
        )

        box = BoxLayout(
            orientation="vertical",
            padding=dp(12),
            spacing=dp(8)
        )

        box.add_widget(
            self.avatar_widget(
                ME.get("avatar", ""),
                ME.get("display_name", "?"),
                size=dp(75)
            )
        )

        box.add_widget(
            Label(
                text=fa("نام نمایشی جدید"),
                font_name=FONT
            )
        )

        box.add_widget(field)

        choose_avatar_button = Button(
            text=fa("تغییر عکس پروفایل"),
            font_name=FONT,
            size_hint_y=None,
            height=dp(44)
        )

        choose_avatar_button.bind(
            on_release=lambda *args: self.choose_avatar()
        )

        box.add_widget(choose_avatar_button)

        save_button = Button(
            text=fa("ذخیره نام"),
            font_name=FONT,
            size_hint_y=None,
            height=dp(44)
        )

        popup = Popup(
            title="PARHAM CHAT - Profile",
            content=box,
            size_hint=(0.88, 0.58)
        )

        def save(*args):
            new_name = field.text.strip()

            if not new_name:
                self.toast("نام نمایشی نمی‌تواند خالی باشد")
                return

            def work():
                global ME

                try:
                    response = self.request(
                        "PATCH",
                        "/me",
                        json={"display_name": new_name}
                    )
                    response.raise_for_status()
                    ME = response.json()

                    Clock.schedule_once(
                        lambda dt: self.update_my_profile_display(),
                        0
                    )
                    Clock.schedule_once(
                        lambda dt: self.load_users(),
                        0
                    )
                    Clock.schedule_once(
                        lambda dt: self.toast("نام با موفقیت تغییر کرد"),
                        0
                    )

                except Exception:
                    Clock.schedule_once(
                        lambda dt: self.toast("ذخیره ناموفق بود"),
                        0
                    )

            threading.Thread(target=work, daemon=True).start()
            popup.dismiss()

        save_button.bind(on_release=save)
        box.add_widget(save_button)

        popup.open()

    # ========================================================
    # PROFILE - AVATAR UPLOAD
    # ========================================================

    def choose_avatar(self):
        chooser = FileChooserIconView(
            filters=["*.png", "*.jpg", "*.jpeg", "*.webp"]
        )

        layout = BoxLayout(
            orientation="vertical",
            spacing=dp(8)
        )
        layout.add_widget(chooser)

        row = BoxLayout(
            size_hint_y=None,
            height=dp(48)
        )

        popup = Popup(
            title="PARHAM CHAT - Choose Avatar",
            content=layout,
            size_hint=(0.94, 0.88)
        )

        def upload(*args):
            if not chooser.selection:
                self.toast("ابتدا یک عکس انتخاب کن")
                return

            path = chooser.selection[0]
            popup.dismiss()

            threading.Thread(
                target=self.upload_avatar,
                args=(path,),
                daemon=True
            ).start()

        row.add_widget(
            Button(
                text=fa("انتخاب عکس"),
                on_release=upload
            )
        )

        row.add_widget(
            Button(
                text=fa("انصراف"),
                on_release=popup.dismiss
            )
        )

        layout.add_widget(row)
        popup.open()

    def upload_avatar(self, path):
        global ME

        try:
            if os.path.getsize(path) > MAX_UPLOAD_SIZE:
                Clock.schedule_once(
                    lambda dt: self.toast(
                        "حجم عکس باید حداکثر ۵ مگابایت باشد"
                    ),
                    0
                )
                return

            with open(path, "rb") as file:
                response = self.request(
                    "POST",
                    "/profile/avatar",
                    files={
                        "file": (
                            os.path.basename(path),
                            file
                        )
                    }
                )

            response.raise_for_status()

            result = response.json()

            # API may return the user directly or nested under "user".
            ME["avatar"] = result.get("avatar", ME.get("avatar", ""))

            Clock.schedule_once(
                lambda dt: self.update_my_profile_display(),
                0
            )

            Clock.schedule_once(
                lambda dt: self.load_users(),
                0
            )

            Clock.schedule_once(
                lambda dt: self.toast("عکس پروفایل تغییر کرد"),
                0
            )

        except Exception as error:
            print("AVATAR ERROR:", error)

            Clock.schedule_once(
                lambda dt: self.toast(
                    "تغییر عکس ناموفق بود؛ اتصال سرور را بررسی کن"
                ),
                0
            )

    # ========================================================
    # NAVIGATION
    # ========================================================

    def go_home(self):
        self.sm.current = "home"
        self.load_users()

    # ========================================================
    # NOTIFICATIONS
    # ========================================================

    def toast(self, message):
        popup = Popup(
            title="PARHAM CHAT",
            content=Label(
                text=fa(message),
                font_name=FONT
            ),
            size_hint=(0.8, 0.25)
        )
        popup.open()


# ============================================================
# RUN
# ============================================================

if __name__ == "__main__":
    NovaApp().run()


