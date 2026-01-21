from lxml import etree

XML = "produtos.xml"
SCHEMA = "produtos.xsd"

def validate(xml_file=XML, xml_schema=SCHEMA) -> bool:
    try:
        schema = etree.XMLSchema(etree.parse(xml_schema))
        xml_doc = etree.parse(xml_file)
        return schema.validate(xml_doc)
    except Exception:
        return False
