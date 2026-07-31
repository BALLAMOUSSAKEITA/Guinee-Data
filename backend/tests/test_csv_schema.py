from app.utils.csv_schema import detect_csv_schema, csv_to_data_dictionary


def test_detect_csv_schema():
    content = b"name,age,active\nAlice,30,true\nBob,25,false\n"
    schema = detect_csv_schema(content)
    assert len(schema["columns"]) == 3
    assert schema["columns"][0]["name"] == "name"
    assert schema["columns"][1]["type"] == "integer"


def test_csv_to_data_dictionary():
    schema = {"columns": [{"name": "id", "type": "integer"}]}
    dictionary = csv_to_data_dictionary(schema)
    assert dictionary[0]["field"] == "id"
    assert dictionary[0]["type"] == "integer"
