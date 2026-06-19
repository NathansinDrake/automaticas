"""All SQL queries in one place, each wrapped in a function."""

from typing import Optional


def get_id_user() -> str:
    return "SELECT id_user FROM profile WHERE identification_number = %s;"


def get_ext_group_id() -> str:
    return (
        "SELECT ext_group_id FROM course_token "
        "WHERE id_user = %s AND period = %s LIMIT 1;"
    )


def get_course_token() -> str:
    return (
        "SELECT p.identification_number, ct.id_user, "
        "ct.id_level_course, ct.ext_group_id, ct.is_active "
        "FROM profile p "
        "INNER JOIN course_token ct ON p.id_user = ct.id_user "
        "WHERE p.identification_number = %s AND ct.period = %s;"
    )


def get_historico() -> str:
    return """
        SELECT * FROM (
            SELECT
                fa.title AS actividad,
                ap.percentage AS porcentaje,
                ap.attempt AS intentos,
                ap.created_at,
                ap.updated_at,
                fu."name" AS unidad,
                fl."name" AS nivel
            FROM activity_percentage ap
            LEFT JOIN group_activity ga ON ap.id_group_activity = ga.id
            LEFT JOIN formulation_activity fa ON ga.id_activity = fa.id
            LEFT JOIN formulation_lesson les ON fa.lesson_id = les.id
            LEFT JOIN formulation_unit fu ON les.unit_id = fu.id
            LEFT JOIN formulation_levelcourse fl ON fu.level_id = fl.id
            WHERE ap.id_user = %s
              AND ap.created_at >= %s
        ) AS datos_estudiante
        ORDER BY unidad ASC, created_at ASC;
    """
