
from rdflib import Graph, Namespace, Literal
from rdflib.namespace import RDF, RDFS

# Create an RDF knowledge graph
kg = Graph()

# Define our EnterpriseFlow namespace
EX = Namespace("http://enterpriseflow.ai/")

kg.bind("ex", EX)

# =====================================
# 1. CREATE EMPLOYEE ENTITIES
# =====================================

kg.add((EX.EMP001, RDF.type, EX.Employee))
kg.add((EX.EMP001, EX.employeeName, Literal("Rahul Sharma")))
kg.add((EX.EMP001, EX.employeeID, Literal("EMP001")))

kg.add((EX.EMP002, RDF.type, EX.Employee))
kg.add((EX.EMP002, EX.employeeName, Literal("Priya Nair")))
kg.add((EX.EMP002, EX.employeeID, Literal("EMP002")))

kg.add((EX.EMP003, RDF.type, EX.Employee))
kg.add((EX.EMP003, EX.employeeName, Literal("Arjun Kumar")))
kg.add((EX.EMP003, EX.employeeID, Literal("EMP003")))

# =====================================
# 2. CREATE DEPARTMENTS
# =====================================

kg.add((EX.Engineering, RDF.type, EX.Department))
kg.add((EX.Engineering, RDFS.label, Literal("Engineering")))

kg.add((EX.Finance, RDF.type, EX.Department))
kg.add((EX.Finance, RDFS.label, Literal("Finance")))

kg.add((EX.ITSupport, RDF.type, EX.Department))
kg.add((EX.ITSupport, RDFS.label, Literal("IT Support")))

# =====================================
# 3. CONNECT EMPLOYEES TO DEPARTMENTS
# =====================================

kg.add((EX.EMP001, EX.worksIn, EX.Engineering))
kg.add((EX.EMP002, EX.worksIn, EX.Finance))
kg.add((EX.EMP003, EX.worksIn, EX.ITSupport))


# =====================================
# 4. ADD EMPLOYEE ACCOUNT STATUS
# =====================================

kg.add((EX.EMP001, EX.accountStatus, Literal("ACTIVE")))
kg.add((EX.EMP002, EX.accountStatus, Literal("LOCKED")))
kg.add((EX.EMP003, EX.accountStatus, Literal("ACTIVE")))


# =====================================
# 5. SAVE THE KNOWLEDGE GRAPH
# =====================================

kg.serialize(
    destination="enterprise_knowledge_graph.ttl",
    format="turtle"
)

print("EnterpriseFlow Knowledge Graph created!")
print("Total RDF triples:", len(kg))
print("Knowledge graph saved successfully.")



# =====================================
# 5. SPARQL QUERY
# =====================================


query = """
PREFIX ex: <http://enterpriseflow.ai/>
PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>

SELECT ?employeeName ?departmentName ?accountStatus
WHERE {
    ?employee a ex:Employee ;
              ex:employeeName ?employeeName ;
              ex:worksIn ?department ;
              ex:accountStatus ?accountStatus .

    ?department rdfs:label ?departmentName .
}
"""

results = kg.query(query)

print("\nEmployee Department Information")
print("--------------------------------")

for row in results:
    print(
        f"Employee: {row.employeeName} | "
        f"Department: {row.departmentName} | "
        f"Status: {row.accountStatus}"
    )



# =====================================
# 6. SEARCH EMPLOYEE BY ID
# =====================================

def get_employee_details(employee_id):

    query = f"""
    PREFIX ex: <http://enterpriseflow.ai/>
    PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>

    SELECT ?name ?department ?status
    WHERE {{
        ?employee ex:employeeID "{employee_id}" ;
                  ex:employeeName ?name ;
                  ex:worksIn ?departmentURI ;
                  ex:accountStatus ?status .

        ?departmentURI rdfs:label ?department .
    }}
    """

    results = kg.query(query)

    for row in results:
        return {
            "employee_id": employee_id,
            "name": str(row.name),
            "department": str(row.department),
            "account_status": str(row.status)
        }

    return None


# Test employee lookup
if __name__ == "__main__":

    employee = get_employee_details("EMP002")

    print("\nEmployee Lookup Test")
    print("--------------------")

    if employee:
        for key, value in employee.items():
            print(f"{key}: {value}")
    else:
        print("Employee not found.")
