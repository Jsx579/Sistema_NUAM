# Prototipo/serializers.py
"""
Serializers para API REST
Convierte modelos Django a JSON y viceversa
"""
from rest_framework import serializers
from decimal import Decimal
from .models import (
    Rol, UsuarioFinal, Calificacion, Factor, 
    Log, Notificacion, ArchivoCarga
)
from .validators import CalificacionValidator


class RolSerializer(serializers.ModelSerializer):
    """Serializer para Rol"""
    class Meta:
        model = Rol
        fields = ['id', 'nombre', 'descripcion']


class UsuarioFinalSerializer(serializers.ModelSerializer):
    """Serializer para UsuarioFinal"""
    rol_nombre = serializers.CharField(source='rol.nombre', read_only=True)
    fecha_reg = serializers.SerializerMethodField()
    
    class Meta:
        model = UsuarioFinal
        fields = [
            'id', 'email', 'nombre',
            'rol', 'rol_nombre', 'is_active', 'fecha_reg'
        ]
        extra_kwargs = {
            'password': {'write_only': True}
        }
    
    def get_fecha_reg(self, obj):
        """Convertir fecha_reg a date si es datetime"""
        if hasattr(obj.fecha_reg, 'date'):
            return obj.fecha_reg.date()
        return obj.fecha_reg
    
    def create(self, validated_data):
        """Crear usuario con contraseña hasheada"""
        password = validated_data.pop('password', None)
        user = UsuarioFinal.objects.create(**validated_data)
        if password:
            user.set_password(password)
            user.save()
        return user


class FactorSerializer(serializers.ModelSerializer):
    """Serializer para Factor con validaciones"""
    
    class Meta:
        model = Factor
        fields = ['id', 'calificacion', 'nombre', 'valor']
    
    def to_representation(self, instance):
        """Formatear valor a 8 decimales"""
        ret = super().to_representation(instance)
        if ret.get('valor') is not None:
            ret['valor'] = f"{Decimal(ret['valor']):.8f}"
        return ret


class CalificacionSerializer(serializers.ModelSerializer):
    """Serializer para Calificación"""
    usuario_creador_nombre = serializers.CharField(source='usuario_creador.email', read_only=True)
    origen_display = serializers.CharField(source='get_origen_display', read_only=True)
    
    class Meta:
        model = Calificacion
        fields = [
            'id', 'ejercicio', 'mercado', 'instrumento',
            'fecha_pago', 'secuencia', 'descripcion', 'dividendo', 'tipo_sociedad',
            'valor_historico', 'origen', 'origen_display',
            'usuario_creador', 'usuario_creador_nombre', 'fecha_creacion',
            'estado', 'observacion', 'factor_actualizacion'
        ]
        read_only_fields = ['creado_por', 'fecha_creacion', 'modificado_por', 'fecha_modificacion']


class CalificacionCreateSerializer(serializers.ModelSerializer):
    """Serializer para crear Calificación con Factores"""
    factores = FactorSerializer(many=True, required=False)
    
    class Meta:
        model = Calificacion
        fields = [
            'ejercicio', 'mercado', 'instrumento',
            'fecha_pago', 'secuencia', 'dividendo', 'tipo_sociedad',
            'valor_historico', 'origen', 'factores', 'descripcion'
        ]
    
    def create(self, validated_data):
        """Crear Calificación con Factores en una transacción"""
        factores_data = validated_data.pop('factores', [])
        calificacion = Calificacion.objects.create(**validated_data)
        
        # Crear múltiples factores si se proporcionan
        for factor_data in factores_data:
            Factor.objects.create(calificacion=calificacion, **factor_data)
        
        return calificacion


class LogSerializer(serializers.ModelSerializer):
    """Serializer para Log"""
    usuario_email = serializers.CharField(source='usuario.email', read_only=True)
    
    class Meta:
        model = Log
        fields = [
            'id', 'usuario', 'usuario_email', 'accion',
            'fecha_hora', 'detalle_cambio'
        ]
        read_only_fields = ['fecha_hora']


class NotificacionSerializer(serializers.ModelSerializer):
    """Serializer para Notificación"""
    usuario_email = serializers.CharField(source='usuario.email', read_only=True)
    
    class Meta:
        model = Notificacion
        fields = [
            'id', 'usuario', 'usuario_email', 'tipo', 'mensaje',
            'fecha_envio', 'leida'
        ]
        read_only_fields = ['fecha_envio']


class ArchivoCargaSerializer(serializers.ModelSerializer):
    """Serializer para ArchivoCarga"""
    cargado_por_email = serializers.CharField(source='cargado_por.email', read_only=True)
    estado_display = serializers.CharField(source='get_estado_display', read_only=True)
    
    class Meta:
        model = ArchivoCarga
        fields = [
            'id', 'cargado_por', 'cargado_por_email', 'nombre_archivo',
            'fecha_carga', 'estado', 'estado_display', 'registros_procesados',
            'registros_exitosos', 'registros_fallidos', 'mensaje_error'
        ]
        read_only_fields = ['fecha_carga', 'cargado_por']


class CargaMasivaSerializer(serializers.Serializer):
    """Serializer para carga masiva de CSV"""
    archivo = serializers.FileField(
        help_text="Archivo CSV con calificaciones tributarias"
    )
    validar_solo = serializers.BooleanField(
        default=False,
        help_text="Si es True, solo valida sin guardar"
    )
    
    def validate_archivo(self, value):
        """Validar que sea un archivo CSV válido"""
        if not value.name.endswith('.csv'):
            raise serializers.ValidationError("El archivo debe ser CSV")
        
        if value.size > 10 * 1024 * 1024:  # 10MB
            raise serializers.ValidationError("El archivo excede 10MB")
        
        return value
