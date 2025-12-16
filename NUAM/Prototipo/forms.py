from django import forms
from .models import Rol, Log, Calificacion, Factor, UsuarioFinal 
from .utils import NOMBRES_FACTORES, validar_suma_factores
from decimal import Decimal 
from django.core.exceptions import ValidationError
from django.forms import modelformset_factory, BaseModelFormSet, inlineformset_factory, BaseInlineFormSet





class RegistroUsuarioForm(forms.Form):
    # Campos existentes
    nombre = forms.CharField(max_length=100, widget=forms.TextInput(attrs={'class': 'form-control'}))
    email = forms.EmailField(max_length=100, widget=forms.EmailInput(attrs={'class': 'form-control'}))
    password = forms.CharField(max_length=100, widget=forms.PasswordInput(attrs={'class': 'form-control'}))
    password_confirm = forms.CharField(max_length=100, widget=forms.PasswordInput(attrs={'class': 'form-control'}),label='Confirmar Contraseña')

    # Campo CORREGIDO para seleccionar el Rol
    rol = forms.ModelChoiceField( # <--- CORRECCIÓN
        queryset=Rol.objects.all(),
        empty_label="Seleccione un Rol",
        label="Rol a Asignar",
        widget=forms.Select(attrs={'class': 'form-control'})
    )

    # Lógica de validación (igual que antes)
    def clean_password_confirm(self):
        password = self.cleaned_data.get('password')
        password_confirm = self.cleaned_data.get('password_confirm')
        
        if password and password_confirm and password != password_confirm:
            raise forms.ValidationError("Las contraseñas no coinciden.")
            
        return password_confirm


class LoginForm(forms.Form):
    email = forms.EmailField(
        max_length=100,
        widget=forms.EmailInput(attrs={'class': 'form-control', 'placeholder': 'Correo Electrónico'})
    )
    password = forms.CharField(
        max_length=100,
        widget=forms.PasswordInput(attrs={'class': 'form-control', 'placeholder': 'Contraseña'}))
    


class AdministradorUsuarioForm(forms.ModelForm):
    password = forms.CharField(
        required=False, 
        widget=forms.PasswordInput(attrs={'class': 'form-control', 'placeholder': 'Dejar vacío para no cambiar'}),
        label='Contraseña'
    )
    
    nombre = forms.CharField(max_length=100, widget=forms.TextInput(attrs={'class': 'form-control'}))
    email = forms.EmailField(max_length=100, widget=forms.EmailInput(attrs={'class': 'form-control'}))

    class Meta:
        model = UsuarioFinal
        fields = ['rol', 'nombre', 'email', 'password'] 
        widgets = {
            'rol': forms.Select(attrs={'class': 'form-control'}),
            }
        
    # ... resto del código (__init__, clean_password, save) se mantiene igual
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if not self.instance.pk:
            self.fields['password'].required = True
            # Cambiamos el placeholder para reflejar que es obligatorio
            self.fields['password'].widget.attrs['placeholder'] = 'Contraseña Obligatoria' 

    def clean_password(self):
        password = self.cleaned_data.get('password')
        
        if not self.instance.pk and not password:
            raise forms.ValidationError("La contraseña es obligatoria para un nuevo usuario.")
        
        return password
        
    def save(self, commit=True):
        usuario = super().save(commit=False)
        
        nueva_password = self.cleaned_data.get('password')
        
        # Caso 1: Creación de usuario (nueva_password siempre estará aquí debido a clean_password)
        # Caso 2: Edición de usuario y se ingresó una nueva contraseña.
        if nueva_password:
            from django.contrib.auth.hashers import make_password
            usuario.password = make_password(nueva_password)
        
        # Caso 3: Edición de usuario y NO se ingresó contraseña.
        # En este caso, el password existente del objeto 'usuario' (que se cargó con super().save(commit=False)) se mantiene.
            
        if commit:
            usuario.save()
        return usuario
    

class CalificacionForm(forms.ModelForm):
    """
    Formulario para crear/editar una Calificación (Paso 1).
    Basado en la Imagen 2 (Modal "Ingresar Calificación").
    """
    class Meta:
        model = Calificacion
        fields = [
            'mercado',
            'instrumento', 
            'descripcion',
            'fecha_pago',
            'secuencia',
            'dividendo',
            'valor_historico',
            'factor_actualizacion',
            'ejercicio',
            'aplica_isfut',
            'tipo_sociedad',
            'origen',
            'observacion',
            # Campos F8-F13 para suma de factores
            'f8_monto',
            'f9_monto',
            'f10_monto',
            'f11_monto',
            'f12_rex',
            'f13_rex'
        ]
        
        widgets = {
            # Mercado
            'mercado': forms.Select(attrs={'class': 'form-select form-select-lg'}),
            
            # Instrumento
            'instrumento': forms.TextInput(attrs={
                'class': 'form-control form-control-lg',
                'placeholder': 'Código del instrumento'
            }),
            
            # Descripción
            'descripcion': forms.TextInput(attrs={
                'class': 'form-control form-control-lg',
                'placeholder': 'Descripción del instrumento'
            }),
            
            # Fecha Pago
            'fecha_pago': forms.DateInput(attrs={
                'class': 'form-control form-control-lg', 
                'type': 'date'
            }),
            
            # Secuencia
            'secuencia': forms.NumberInput(attrs={
                'class': 'form-control form-control-lg',
                'min': 10001,
                'placeholder': 'Mayor a 10,000'
            }),
            
            # Dividendo
            'dividendo': forms.NumberInput(attrs={
                'class': 'form-control form-control-lg',
                'step': '0.01',
                'placeholder': '0.00'
            }),
            
            # Valor Histórico
            'valor_historico': forms.NumberInput(attrs={
                'class': 'form-control form-control-lg', 
                'step': '0.00000001',
                'placeholder': '0.00000000'
            }),
            
            # Factor de Actualización
            'factor_actualizacion': forms.NumberInput(attrs={
                'class': 'form-control form-control-lg', 
                'step': '0.00000001',
                'placeholder': '0.00000000'
            }),
            
            # Ejercicio (Año)
            'ejercicio': forms.NumberInput(attrs={
                'class': 'form-control form-control-lg', 
                'min': 2000, 
                'max': 2100,
                'placeholder': '2025'
            }),
            
            # ISFUT Checkbox
            'aplica_isfut': forms.CheckboxInput(attrs={
                'class': 'form-check-input'
            }),
            
            # Tipo de Sociedad
            'tipo_sociedad': forms.Select(attrs={
                'class': 'form-select form-select-lg'
            }),
            
            # Origen
            'origen': forms.Select(attrs={
                'class': 'form-select form-select-lg'
            }),
            
            # Observación
            'observacion': forms.Textarea(attrs={
                'class': 'form-control', 
                'rows': 3,
                'placeholder': 'Observaciones o comentarios adicionales...'
            }),
            
            # Campos F8-F13 para suma de factores
            'f8_monto': forms.NumberInput(attrs={
                'class': 'form-control factor-input',
                'step': '0.00000001',
                'placeholder': '0.00000000',
                'data-factor': 'f8'
            }),
            'f9_monto': forms.NumberInput(attrs={
                'class': 'form-control factor-input',
                'step': '0.00000001',
                'placeholder': '0.00000000',
                'data-factor': 'f9'
            }),
            'f10_monto': forms.NumberInput(attrs={
                'class': 'form-control factor-input',
                'step': '0.00000001',
                'placeholder': '0.00000000',
                'data-factor': 'f10'
            }),
            'f11_monto': forms.NumberInput(attrs={
                'class': 'form-control factor-input',
                'step': '0.00000001',
                'placeholder': '0.00000000',
                'data-factor': 'f11'
            }),
            'f12_rex': forms.NumberInput(attrs={
                'class': 'form-control factor-input',
                'step': '0.00000001',
                'placeholder': '0.00000000',
                'data-factor': 'f12'
            }),
            'f13_rex': forms.NumberInput(attrs={
                'class': 'form-control factor-input',
                'step': '0.00000001',
                'placeholder': '0.00000000',
                'data-factor': 'f13'
            }),
        }
        
        labels = {
            'mercado': 'Mercado',
            'instrumento': 'Instrumento',
            'descripcion': 'Descripción',
            'fecha_pago': 'Fecha Pago',
            'secuencia': 'Secuencia Evento',
            'dividendo': 'Dividendo',
            'valor_historico': 'Valor Histórico',
            'factor_actualizacion': 'Factor de Actualización',
            'ejercicio': 'Año',
            'aplica_isfut': 'Aplicar ISFUT',
            'tipo_sociedad': 'Tipo de Sociedad',
            'origen': 'Origen',
            'observacion': 'Observación / Comentario',
            # Campos F8-F13
            'f8_monto': 'F8 - Monto',
            'f9_monto': 'F9 - Monto',
            'f10_monto': 'F10 - Monto',
            'f11_monto': 'F11 - Monto',
            'f12_rex': 'F12 - REX',
            'f13_rex': 'F13 - REX',
        }
        
        help_texts = {
            'secuencia': 'Debe ser mayor a 10,000',
            'valor_historico': '8 decimales',
            'factor_actualizacion': '8 decimales',
            'f8_monto': 'Factor 8 - Monto (8 decimales)',
            'f9_monto': 'Factor 9 - Monto (8 decimales)',
            'f10_monto': 'Factor 10 - Monto (8 decimales)',
            'f11_monto': 'Factor 11 - Monto (8 decimales)',
            'f12_rex': 'Factor 12 - REX (8 decimales)',
            'f13_rex': 'Factor 13 - REX (8 decimales)',
        }

    def clean_secuencia(self):
        """Validación personalizada para secuencia"""
        secuencia = self.cleaned_data.get('secuencia')
        if secuencia and secuencia <= 10000:
            raise ValidationError('La secuencia debe ser mayor a 10,000')
        return secuencia
    
    def clean(self):
        """Validación personalizada para suma de factores F8-F13"""
        cleaned_data = super().clean()
        
        # Obtener valores F8-F13
        f8_monto = cleaned_data.get('f8_monto', Decimal('0'))
        f9_monto = cleaned_data.get('f9_monto', Decimal('0'))
        f10_monto = cleaned_data.get('f10_monto', Decimal('0'))
        f11_monto = cleaned_data.get('f11_monto', Decimal('0'))
        f12_rex = cleaned_data.get('f12_rex', Decimal('0'))
        f13_rex = cleaned_data.get('f13_rex', Decimal('0'))
        
        # Calcular suma total de factores F8-F13
        suma_factores = f8_monto + f9_monto + f10_monto + f11_monto + f12_rex + f13_rex
        
        # Validar que la suma no exceda un límite razonable (opcional)
        limite_maximo = Decimal('999999999.99999999')  # Límite muy alto, ajustar según necesidades
        
        if suma_factores > limite_maximo:
            raise ValidationError(
                f'La suma de los factores F8-F13 ({suma_factores}) excede el límite máximo permitido ({limite_maximo})'
            )
        
        # Agregar la suma calculada a los datos limpios para uso posterior
        cleaned_data['suma_factores_f8_f13'] = suma_factores
        
        return cleaned_data

class FactorForm(forms.ModelForm):
    """Formulario para editar un Factor individual"""
    class Meta:
        model = Factor
        fields = ['nombre', 'valor']
        widgets = {
            'nombre': forms.HiddenInput(),  # Campo oculto
            'valor': forms.NumberInput(attrs={
                'class': 'form-control form-control-sm factor-input', 
                'step': '0.00000001',
                'placeholder': '0.00000000'
            }),
        }

# --- Formset para manejar los 29 Factores ---
# Establecemos extra=0 porque no queremos añadir nuevos factores, sino editar los 29 existentes.


def get_calificacion_creation_formset(data=None):
    """
    Genera un FormSet con 30 factores iniciales para creación.
    Usado en el paso de creación inicial si se necesita.
    """
    initial_data = [
        {'nombre': nombre, 'valor': Decimal('0.00000000')} 
        for nombre in NOMBRES_FACTORES
    ]
    
    CreationFactorFormSet = modelformset_factory(
        Factor,
        form=FactorForm,
        extra=30,  # Crear 30 formularios vacíos
        can_delete=False
    )
    
    return CreationFactorFormSet(
        data=data, 
        queryset=Factor.objects.none(), 
        initial=initial_data
    )


class BaseFactorFormSet(BaseInlineFormSet):
    """
    FormSet personalizado con validación de suma de factores críticos.
    Valida que los factores 8-19 no excedan 1.0 en total.
    IMPORTANTE: Debe heredar de BaseInlineFormSet, NO de BaseModelFormSet
    """
    
    def clean(self):
        """Validación a nivel de FormSet"""
        super().clean()
        
        # Si hay errores en formularios individuales, no validar
        if any(self.errors):
            return
        
        # Calcular suma de factores críticos (8-19)
        suma = Decimal('0.00000000')
        
        for i, form in enumerate(self.forms):
            # Los primeros 12 formularios son los factores 8-19
            if i < 12 and form.cleaned_data and not form.cleaned_data.get('DELETE'):
                valor = form.cleaned_data.get('valor', Decimal('0'))
                if valor:
                    suma += Decimal(str(valor))
        
        # Validar que no exceda 1.0
        limite = Decimal('1.00000000')
        
        if suma > limite:
            diferencia = suma - limite
            raise ValidationError(
                f"La suma de los Factores 8 al 19 excede el límite permitido. "
                f"Suma actual: {suma.normalize()} (excede en {diferencia.normalize()}). "
                f"Máximo permitido: 1.0"
            )
        
        print(f"✓ Validación exitosa. Suma factores 8-19: {suma}")
        
FactorFormSet = inlineformset_factory(
    Calificacion,           # Modelo padre
    Factor,                 # Modelo hijo
    form=FactorForm,        # Formulario a usar
    formset=BaseFactorFormSet,  # FormSet personalizado con validación
    fields=['nombre', 'valor'],
    extra=0,                # No crear formularios extra
    can_delete=False,       # No permitir eliminar factores
    max_num=30,             # Máximo 30 factores
    validate_max=True
)
        
    