import os
from dotenv import load_dotenv
from flask import Flask, request, jsonify
from supabase import create_client, Client

load_dotenv()

SUPABASE_URL: str = os.getenv("SUPABASE_URL")
SUPABASE_SECRET_KEY: str = os.getenv("SUPABASE_SECRET_KEY")

s_supabase: Client = create_client(SUPABASE_URL, SUPABASE_SECRET_KEY)

app = Flask(__name__)

def rpc(fn_name: str, params: dict):
    try:
        res = s_supabase.rpc(fn_name, params).execute()
        return res.data or []
    except Exception as e:
        # spec: XML Service must return bug errors
        return {"error": f"BUG_XML_SERVICE_RPC fn={fn_name} error={e}"}, 500

@app.route("/health", methods=["GET"])
def health():
    return jsonify({"status": "ok"})

# 1) Filter products by categoria + max_preco
@app.route("/bi/products", methods=["GET"])
def bi_products():
    categoria = request.args.get("categoria")
    max_preco = request.args.get("max_preco")

    if not categoria or max_preco is None:
        return jsonify({"error": "Missing categoria or max_preco"}), 400

    try:
        max_preco = float(max_preco)
    except ValueError:
        return jsonify({"error": "max_preco must be numeric"}), 400

    result = rpc(
        "bi_products_filter",
        {"p_categoria": categoria, "p_max_preco": max_preco},
    )


    if isinstance(result, tuple):
        body, status = result
        return jsonify(body), status

    return jsonify(result)

# 2) Aggregation: count products per categoria per document
@app.route("/bi/category-count", methods=["GET"])
def bi_category_count():
    result = rpc("bi_category_counts", {})

    if isinstance(result, tuple):
        body, status = result
        return jsonify(body), status

    return jsonify(result)

# 3) Transformation: days until delivery
@app.route("/bi/delivery-days", methods=["GET"])
def bi_delivery_days():
    ref_date = request.args.get("ref_date")
    print("ref_date =", repr(ref_date))

    if not ref_date:
        return jsonify({"error": "Missing ref_date (YYYY-MM-DD)"}), 400

    result = rpc("bi_delivery_days", {"ref_date": ref_date})

    if isinstance(result, tuple):
        body, status = result
        return jsonify(body), status

    return jsonify(result)

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8000, debug=True)
