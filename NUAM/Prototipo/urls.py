from django.urls import path
from .views import( home, inicioSesion, cargaArchivo, bienvenida, clasificacionesTributarias, ingresoTributaria, inicioSesionAuditor, inicioSesionCorredor, registroUsuario, registroAuditor, registroCorredor, cerrarSesion,
    panel_administrador,panel_auditor,panel_corredor,
    usuario_crear,usuario_editar, usuario_eliminar, visualizarTributaria, modificarClasificaciones,
    calificacion_crear_paso1, calificacion_crear_paso2,calificacion_eliminar, calificacion_continuar,calificacion_factores_ajax,calificacion_editar, calificacion_editar_paso2, calificacion_editar_factores_f8_f13,   
    calificacion_revisar, calificacion_detalle, panel_reportes, generar_reporte_calificaciones_csv, generar_reporte_logs_csv, reportes, formato_archivo, carga_por_monto, ingreso_manual_monto, test_botones)


urlpatterns = [
    path('Clasificacion/', home, name='Clasificacion'),
    path('InicioSesion/', inicioSesion, name='InicioSesion'),
    path('CargaArchivo/', cargaArchivo, name='CargaArchivo'),
    path('Bienvenida/', bienvenida, name='Bienvenida'),
    path('ClasificacionesTributarias/', clasificacionesTributarias, name='ClasificacionesTributarias'),
    path('Reportes/', reportes, name='Reportes'),
    
    path('InicioSesionAuditor/', inicioSesionAuditor, name='InicioSesionAuditor'),
    path('InicioSesionCorredor/', inicioSesionCorredor, name='InicioSesionCorredor'),
    path('RegistroUsuario/', registroUsuario, name='RegistroUsuario'),
    path('RegistroAuditor/', registroAuditor, name='RegistroAuditor'),
    path('RegistroCorredor/', registroCorredor, name='RegistroCorredor'),
    path('VisualizarTributaria/', visualizarTributaria, name='VisualizarTributaria'),
    path('ModificarClasificaciones/', modificarClasificaciones, name='ModificarClasificaciones'),

    path('CerrarSesion/', cerrarSesion, name='CerrarSesion'),
    path('PanelAdministrador/', panel_administrador, name='PanelAdministrador'),
    path('PanelAuditor/', panel_auditor, name='PanelAuditor'),
    path('PanelCorredor/', panel_corredor, name='PanelCorredor'),

    # CRUD Usuario
    path('PanelAdministrador/crear/', usuario_crear, name='UsuarioCrear'),
    path('PanelAdministrador/editar/<int:id_usuario>/', usuario_editar, name='UsuarioEditar'),
    path('PanelAdministrador/eliminar/<int:id_usuario>/', usuario_eliminar, name='UsuarioEliminar'),

    # CRUD Calificaciones
    path('calificacion/crear/paso1/', calificacion_crear_paso1, name='calificacion_crear_paso1'),
    path('calificacion/crear/paso2/<int:pk>/',calificacion_crear_paso2, name='calificacion_crear_paso2'),
    path('calificacion/detalle/<int:pk>/', calificacion_detalle, name='calificacion_detalle'),
    path('calificacion/editar/<int:pk>/', calificacion_editar, name='calificacion_editar'),
    path('calificacion/editar/paso2/<int:pk>/', calificacion_editar_paso2, name='calificacion_editar_paso2'),
    path('calificacion/editar/factores-f8-f13/<int:pk>/', calificacion_editar_factores_f8_f13, name='calificacion_editar_factores_f8_f13'),
    path('calificacion/eliminar/<int:pk>/', calificacion_eliminar, name='calificacion_eliminar'),  
    path('calificacion/continuar/<int:pk>/', calificacion_continuar, name='calificacion_continuar'),
    path('calificacion/<int:pk>/factores/', calificacion_factores_ajax, name='calificacion_factores_ajax'),
    
    #Auditor
    path('PanelAuditor/revisar/<int:pk>/', calificacion_revisar, name='CalificacionRevisar'),
    path('PanelAuditor/Reportes/', panel_reportes, name='PanelReportes'),
    path('PanelAuditor/Reportes/CalificacionesCSV/', generar_reporte_calificaciones_csv, name='ReporteCalificacionesCSV'),
    path('PanelAuditor/Reportes/LogsCSV/', generar_reporte_logs_csv, name='ReporteLogsCSV'),
    path('VisualizarTributaria/', visualizarTributaria, name='VisualizarTributaria'), 
    
    
    # Formato de Archivo
    path('FormatoArchivo/', formato_archivo, name='FormatoArchivo'),
    
    # Carga por Monto
    path('CargaPorMonto/', carga_por_monto, name='CargaPorMonto'),
    path('IngresoManualMonto/', ingreso_manual_monto, name='IngresoManualMonto'),
    
    # Test de Botones
    path('test-botones/', test_botones, name='test_botones'),
]
    
