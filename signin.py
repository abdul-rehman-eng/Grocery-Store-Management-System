from kivy.uix.boxlayout import BoxLayout

class SignWindow(BoxLayout):
    def __init__(self, **kwargs):
        super(SignWindow, self).__init__(**kwargs)

    def validate_user(self):
        user = self.ids.username_field.text
        pwd = self.ids.pwd_field.text
        info = self.ids.info

        uname = user
        password = pwd

        if uname == '' and password == '':
            info.text = "[color=#FF0000]Username and/ or password required[/color]"
        else:
            if uname == 'admin' and password == 'admin':
                info.text = "[color=#00FF00]login successful[/color]"
                from kivy.app import App
                App.get_running_app().on_login_success()
            else:
                info.text = "[color=#FF0000]Invalid Username or Password[/color]"

    def show_password(self, show):
        pwd_field = self.ids.pwd_field
        if show:
            pwd_field.password = False
            pwd_field.right_icon = "eye"
        else:
            pwd_field.password = True
            pwd_field.right_icon = "eye-off"
            