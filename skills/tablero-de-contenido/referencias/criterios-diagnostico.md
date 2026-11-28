# Criterios para diagnosticar un reel

## Las métricas y qué dicen
| Métrica | Qué mide | Qué la mueve |
|---|---|---|
| **Hook rate** (`retencion3s`) | % de vistas que pasan los 3 primeros segundos | La primera imagen y el primer texto: si frena el dedo y promete algo concreto |
| **Retención** (`retencion`) | Tiempo medio visto ÷ duración | Que el desarrollo cumpla lo que prometió el gancho; la duración (los muy largos caen) |
| **Vistas** y `vistasX` | Alcance contra la mediana de los últimos 20 reels | Hook + retención + compartidos; los ángulos abiertos llegan a más |
| **Pidieron la palabra** (`leads`, y cada mil vistas) | Conversión: quién comentó la palabra clave del llamado | Que el ángulo filtre al cliente con su dolor, un regalo o una oferta concreta, y que la palabra esté en el video y el texto |
| **Guardados + compartidos cada mil** | Utilidad o identificación | Contenido que sirve (se guarda) o que retrata al cliente (se comparte) |

La base de comparación es **la propia cuenta** (medianas de `stats.json`), no números de otras cuentas.

## El rol del ángulo cambia la vara
- **Atracción**: se juzga primero por vistas, hook y retención. Pocos pedidos es esperable.
- **Conversión**: se esperan menos vistas, y está bien. Se juzga por pedidos cada mil vistas. Si tiene menos vistas **y** menos pedidos, el problema está en el arranque (hook), no en el ángulo.
- **Sin ángulo**: se mira todo y se propone uno («ángulo propuesto: …» en observaciones, para que el usuario confirme).

## Umbrales del veredicto (el script los sugiere; el criterio final es tuyo)
- **Ganador**: atracción con 2× la mediana de vistas o más; conversión con 3 pedidos o más y 1,5× la tasa promedio.
- **Bien**: 1,25× en vistas, o pedidos claramente arriba del promedio.
- **Bajo**: menos de 0,8× en vistas con hook bajo la mediana, o conversión sin pedidos.
- **Normal**: el resto. **En curso**: menos de 7 días. **Sin datos**: sin vistas (conector básico).
- Con menos de 8 reels de 7 días o más, la base es chica: decilo en el diagnóstico.

## Cómo escribir el «por qué»
1. Primero el número que decide (vistas × mediana, hook, retención, pedidos).
2. Después la causa **observable**: el arranque (texto e imagen del primer segundo, lo que dice el texto de la publicación), la duración, el formato, el ángulo y su rol, la palabra y lo que se ofrece. Compará con piezas del mismo ángulo o formato.
3. Cerrá con qué repetir o qué cambiar en la próxima.
4. 2 a 4 frases, claras, en el idioma y el tono del usuario. No inventes causas que no se ven en los datos; si no se sabe, decilo.

## Cuidados
- Los pedidos cuentan usuarios distintos. Si amigos o empleados comentan casi todo e inflan una pieza chica, aclaralo.
- Un pedido es una señal, no una venta: las conversaciones y ventas las carga el usuario en la pieza.
- La API no da: % de no seguidores por reel, curva de retención segundo a segundo ni seguidores ganados por reel.
- Usá lo que dice la ficha (`config/contexto`): objetivo, público y lo aprendido en meses anteriores.
