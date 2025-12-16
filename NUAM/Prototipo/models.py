from django.db import models
from django.contrib.auth.models import AbstractBaseUser, BaseUserManager, PermissionsMixin
from django.utils import timezone
import datetime
from decimal import Decimal
from django.core.validators import MinValueValidator, MaxValueValidator
TIPO_SOCIEDAD_CHOICES = (
    ('A', 'Anónima (S.A.)'),
    ('L', 'Limitada (LTDA.)'),
    ('O', 'Otra'),)

MERCADO_CHOICES = (
    ('RF', 'Renta Fija'),
    ('RV', 'Renta Variable'),
    ('OT', 'Otros'),
)
ORIGEN_CHOICES = (
    ('MANUAL', 'corredor'),
    ('ARCHIVO', 'Archivo'),
    ('SISTEMA', 'Sistema'),

)

# --- CLASES BASE DEL SISTEMA ---

class Rol(models.Model):
    # PK_ID_Rol: serial (se crea automáticamente en Django)
    nombre = models.CharField(max_length=100, unique=True, verbose_name="Nombre del Rol")
    descripcion = models.CharField(max_length=100)

    class Meta:
        verbose_name = "Rol de Usuario"
        verbose_name_plural = "Roles de Usuario"

    def __str__(self):
        return self.nombre

# --- GESTOR DE USUARIO PERSONALIZADO ---
# Necesario si utilizas AbstractBaseUser

class UsuarioFinalManager(BaseUserManager):
    def create_user(self, email, password=None, rol=None, **extra_fields):
        if not email:
            raise ValueError('El email debe ser establecido')
        email = self.normalize_email(email)
        user = self.model(email=email, **extra_fields) 
        
        # 1. Asignamos el objeto Rol (si fue pasado)
        if rol is not None:
            user.rol = rol 
        
        # 2. Configuramos la contraseña y guardamos
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_superuser(self, email, password, **extra_fields):
        # 1. Aseguramos los campos por defecto para superusuario
        extra_fields.setdefault('is_staff', True)
        extra_fields.setdefault('is_superuser', True)
        extra_fields.setdefault('is_active', True)

        from .models import Rol 
        # 2. Buscamos el objeto Rol 'Administrador'
        try:
            rol_admin = Rol.objects.get(nombre='Administrador')
        except Rol.DoesNotExist:
            raise ValueError("El Rol 'Administrador' no existe. Asegúrate de haber corrido las migraciones de datos.")
        extra_fields.pop('rol', None) 
        
        # 3. Llamamos a create_user, pasando el OBJETO Rol explícitamente
        return self.create_user(email, password, rol=rol_admin, **extra_fields)

# --- CLASE USUARIO FINAL (UsuarioFinal) ---
# Hereda de AbstractBaseUser y PermissionsMixin para un usuario personalizado

class UsuarioFinal(AbstractBaseUser, PermissionsMixin):
    rol = models.ForeignKey(Rol, on_delete=models.PROTECT, null=True, verbose_name="Rol Asignado") 
    
    nombre = models.CharField(max_length=100)
    email = models.EmailField(max_length=100, unique=True)
    password = models.CharField(max_length=128) 
    fecha_reg = models.DateField(default=timezone.now)
    is_staff = models.BooleanField(default=False)
    is_active = models.BooleanField(default=True)
    
    USERNAME_FIELD = 'email' 
    REQUIRED_FIELDS = ['nombre', 'rol']

    objects = UsuarioFinalManager()

    class Meta:
        verbose_name = "Usuario del Sistema"
        verbose_name_plural = "Usuarios del Sistema"

    def __str__(self):
        return self.email
    
    def consultarDatos(self):
        """Implementa la funcionalidad consultarDatos()"""
        return {
            'nombre': self.nombre, 
            'email': self.email, 
            'rol': self.rol.nombre if self.rol else 'Sin Rol'
        }


# --- CLASES DE ENTIDADES ---

class ArchivoCarga(models.Model):
    cargado_por = models.ForeignKey(UsuarioFinal, on_delete=models.SET_NULL, null=True) 

    nombre = models.CharField(max_length=100)
    fecha_carga = models.DateField(default=timezone.now)
    estado = models.CharField(max_length=20)

    def __str__(self):
        return f"Archivo: {self.nombre} ({self.estado})"


class Calificacion(models.Model):
    # ===========================
    # CAMPOS QUE SE VEN EN LA TABLA (Imagen 1)
    # ===========================
    
    # Columna: Ejercicio
    ejercicio = models.IntegerField(
        validators=[MinValueValidator(2000), MaxValueValidator(2100)],
        verbose_name="Ejercicio (Año)"
    )
    
    # Columna: MERCADO
    mercado = models.CharField(
        max_length=10,
        verbose_name="Mercado",
        default="AC"
    )
    
    # Columna: NEMOTECNICO (Instrumento)
    nemotecnico = models.CharField(
        max_length=100,
        verbose_name="Nemotécnico",
        default="DEFAULT"
    )
    
    # Columna: Instrumento (mantener para compatibilidad)
    instrumento = models.CharField(
        max_length=100,
        verbose_name="Instrumento/NEMO",
        blank=True,
        null=True
    )
    
    # Columna: FEC_PAGO
    fec_pago = models.DateField(
        verbose_name="Fecha Pago",
        default=timezone.now
    )
    
    # Columna: Fecha Pago (mantener para compatibilidad)
    fecha_pago = models.DateField(
        verbose_name="Fecha Pago (Legacy)",
        blank=True,
        null=True
    )
    
    # Columna: SEC_EVE
    sec_eve = models.CharField(
        max_length=50,
        verbose_name="Secuencia Evento",
        default="100000000"
    )
    
    # Columna: DESCRIPCION
    descripcion = models.CharField(
        max_length=255,
        verbose_name="Descripción",
        default="Sin descripción"
    )
    
    # Columna: Secuencia Evento (mantener para compatibilidad)
    secuencia = models.IntegerField(
        null=True,
        blank=True,
        validators=[MinValueValidator(10001)],
        verbose_name="Secuencia Evento (Legacy)"
    )
    
    # Columna: Factor de Actualización
    factor_actualizacion = models.DecimalField(
        max_digits=18,
        decimal_places=8,
        default=Decimal('0.00000000'),
        verbose_name="Factor Actualización"
    )
    
    # ===========================
    # CAMPOS DE MONTOS Y FACTORES (F8-F13)
    # ===========================
    
    # Columna: F8 - MONTO
    f8_monto = models.DecimalField(
        max_digits=18,
        decimal_places=8,
        default=Decimal('0.00000000'),
        verbose_name="F8 - Monto"
    )
    
    # Columna: F9 - MONTO
    f9_monto = models.DecimalField(
        max_digits=18,
        decimal_places=8,
        default=Decimal('0.00000000'),
        verbose_name="F9 - Monto"
    )
    
    # Columna: F10 - MONTO
    f10_monto = models.DecimalField(
        max_digits=18,
        decimal_places=8,
        default=Decimal('0.00000000'),
        verbose_name="F10 - Monto"
    )
    
    # Columna: F11 - MONTO
    f11_monto = models.DecimalField(
        max_digits=18,
        decimal_places=8,
        default=Decimal('0.00000000'),
        verbose_name="F11 - Monto"
    )
    
    # Columna: F12 - REX
    f12_rex = models.DecimalField(
        max_digits=18,
        decimal_places=8,
        default=Decimal('0.00000000'),
        verbose_name="F12 - REX"
    )
    
    # Columna: F13 - REX
    f13_rex = models.DecimalField(
        max_digits=18,
        decimal_places=8,
        default=Decimal('0.00000000'),
        verbose_name="F13 - REX"
    )
    
    # ===========================
    # CAMPOS ADICIONALES DEL FORMULARIO
    # ===========================
    
    dividendo = models.DecimalField(
        max_digits=18,
        decimal_places=2,
        default=Decimal('0.00'),
        verbose_name="Dividendo"
    )
    
    valor_historico = models.DecimalField(
        max_digits=18,
        decimal_places=8,
        default=Decimal('0.00000000'),
        verbose_name="Valor Histórico"
    )
    
    evento_capital = models.CharField(
        max_length=255,
        blank=True,
        null=True,
        verbose_name="Evento Capital"
    )
    
    ingreso_por_montos = models.BooleanField(
        default=False,
        verbose_name="Ingreso por Montos"
    )
    
    aplica_isfut = models.BooleanField(
        default=False,
        verbose_name="ISFUT"
    )
    
    tipo_sociedad = models.CharField(
        max_length=1,
        choices=TIPO_SOCIEDAD_CHOICES,
        default='A',
        verbose_name="Tipo Sociedad"
    )
    
    # ===========================
    # SISTEMA
    # ===========================
    
    usuario_creador = models.ForeignKey(
        'UsuarioFinal',
        on_delete=models.CASCADE,
        # CAMBIO CLAVE: Asigna el ID del usuario que será el creador por defecto
        # (Asegúrate de que este ID (ej. 1) exista en tu tabla UsuarioFinal)
        default=1 
    )
    
    estado = models.CharField(
        max_length=20,
        default="Pendiente"
    )
    
    fecha_creacion = models.DateTimeField(
        auto_now_add=True
    )
    
    origen = models.CharField(
        max_length=20,
        choices=ORIGEN_CHOICES,
        default="MANUAL"
    )
    
    observacion = models.TextField(
        blank=True,
        null=True
    )
    
    class Meta:
        verbose_name = "Calificación Tributaria"
        verbose_name_plural = "Calificaciones Tributarias"
        ordering = ['-fecha_creacion']
        constraints = [
            models.UniqueConstraint(
                fields=['ejercicio', 'mercado', 'instrumento', 'secuencia', 'usuario_creador'],
                name='unique_calificacion'
            )
        ]
    
    def __str__(self):
        return f"{self.ejercicio} | {self.instrumento} | {self.descripcion[:30]}"


class Factor(models.Model):
    calificacion = models.ForeignKey(Calificacion, on_delete=models.CASCADE)
    nombre = models.CharField(max_length=100)
    valor = models.DecimalField(max_digits=18, decimal_places=8) 

    def __str__(self):
        return f"Factor: {self.nombre} ({self.valor})"


class Notificacion(models.Model):
    usuario = models.ForeignKey(UsuarioFinal, on_delete=models.CASCADE)

    tipo = models.CharField(max_length=50)
    mensaje = models.CharField(max_length=4000)
    fecha_envio = models.DateField(default=timezone.now)
    leida = models.BooleanField(default=False)

    def __str__(self):
        return f"Notificación para {self.usuario.email} ({self.tipo})"


class Log(models.Model):
    usuario = models.ForeignKey(UsuarioFinal, on_delete=models.SET_NULL, null=True, verbose_name="Usuario que realizó la acción")
    accion = models.CharField(max_length=50, verbose_name="Tipo de Acción")
    fecha_hora = models.DateTimeField(default=timezone.now)
    detalle_cambio = models.TextField(verbose_name="Detalle del Cambio/Resultado")

    class Meta:
        verbose_name = "Registro de Actividad"
        verbose_name_plural = "Logs de Actividad"

    def __str__(self):
        return f"Log: {self.accion} por {self.usuario.email if self.usuario else 'N/A'}"
    
    def marcarComoLeido(self):
        """
        Implementa la funcionalidad marcarComoLeido() de la clase Registro.
        Nota: Esto se implementaría típicamente en la tabla Notificación, pero se incluye aquí para
        respetar el diagrama (aunque no tiene un campo 'leído' en la tabla Log).
        """
        # Aquí iría la lógica si se necesitara marcar logs como 'revisados' por el Auditor
        pass