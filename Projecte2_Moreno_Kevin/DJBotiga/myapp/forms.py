from django import forms

class CreateNewProj(forms.Form):
    name = forms.CharField(label="Nombre de Projecto",max_length=200)
