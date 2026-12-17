
from pathlib import Path
import importlib.util

# Locate the existing Knowledge Graph file
BASE_DIR = Path(__file__).resolve().parents[3]

KG_FILE = (
    BASE_DIR
    / "backend"
    / "app"
    / "knowledge_graph"
    / "knowledge_graph.py"
)

# Load the Python file directly
spec = importlib.util.spec_from_file_location(
    "enterprise_kg",
    KG_FILE
)

kg_module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(kg_module)

get_employee_details = kg_module.get_employee_details


def search_employee_in_graph(employee_id: str):

    employee = get_employee_details(employee_id)

    if not employee:
        return {
            "success": False,
            "message": (
                f"Employee {employee_id} not found "
                "in Knowledge Graph."
            )
        }

    return {
        "success": True,
        "employee": employee
    }


if __name__ == "__main__":

    result = search_employee_in_graph("EMP002")

    print("\nEnterpriseFlow Knowledge Graph Tool")
    print("-----------------------------------")

    print(result)
