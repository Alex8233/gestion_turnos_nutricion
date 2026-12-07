from google.genai import types


HERRAMIENTAS = types.Tool(
    function_declarations=[

        types.FunctionDeclaration(
            name="consultar_turnos_por_estado",
            description=(
                "Consulta la cantidad de turnos agrupados "
                "por estado: Reservado, Realizado, "
                "Cancelado y Ausente."
            ),
            parameters=types.Schema(
                type=types.Type.OBJECT,
                properties={
                    "desde": types.Schema(
                        type=types.Type.STRING,
                        description="Fecha inicial YYYY-MM-DD"
                    ),
                    "hasta": types.Schema(
                        type=types.Type.STRING,
                        description="Fecha final YYYY-MM-DD"
                    )
                },
                required=["desde", "hasta"]
            )
        ),

        types.FunctionDeclaration(
            name="consultar_turnos_por_modalidad",
            description=(
                "Consulta la cantidad de turnos "
                "presenciales y virtuales."
            ),
            parameters=types.Schema(
                type=types.Type.OBJECT,
                properties={
                    "desde": types.Schema(
                        type=types.Type.STRING,
                        description="Fecha inicial YYYY-MM-DD"
                    ),
                    "hasta": types.Schema(
                        type=types.Type.STRING,
                        description="Fecha final YYYY-MM-DD"
                    )
                },
                required=["desde", "hasta"]
            )
        ),

        types.FunctionDeclaration(
            name="consultar_ingresos",
            description=(
                "Consulta los ingresos totales y la "
                "cantidad de pagos durante un periodo."
            ),
            parameters=types.Schema(
                type=types.Type.OBJECT,
                properties={
                    "desde": types.Schema(
                        type=types.Type.STRING,
                        description="Fecha inicial YYYY-MM-DD"
                    ),
                    "hasta": types.Schema(
                        type=types.Type.STRING,
                        description="Fecha final YYYY-MM-DD"
                    )
                },
                required=["desde", "hasta"]
            )
        ),

        types.FunctionDeclaration(
            name="consultar_saldo_pendiente",
            description=(
                "Consulta el saldo total pendiente de cobro "
                "y la cantidad de prestaciones con deuda."
            ),
            parameters=types.Schema(
                type=types.Type.OBJECT,
                properties={}
            )
        )

    ]
)