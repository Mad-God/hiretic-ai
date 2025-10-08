from django import forms


class SignupForm(forms.Form):
    email = forms.EmailField()
    name = forms.CharField(max_length=255, required=False)
    password = forms.CharField(widget=forms.PasswordInput)


class LoginForm(forms.Form):
    email = forms.EmailField(
        widget=forms.EmailInput(attrs={'class': 'form-control', 'placeholder': 'Enter your email'})
    )
    password = forms.CharField(
        widget=forms.PasswordInput(attrs={'class': 'form-control', 'placeholder': 'Enter your password'})
    )



class PasswordResetRequestForm(forms.Form):
    email = forms.EmailField()


class PasswordResetConfirmForm(forms.Form):
    password = forms.CharField(widget=forms.PasswordInput)


class ProfileEditForm(forms.Form):
    name = forms.CharField(max_length=255, required=False)

