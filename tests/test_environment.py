"""Every committed library imports and does a tiny real operation."""

from io import BytesIO

import networkx as nx
import plotly.graph_objects as go
import streamlit
from google import genai
from reportlab.pdfgen import canvas


def test_networkx_detects_cycles():
    assert not nx.is_directed_acyclic_graph(nx.DiGraph([(1, 2), (2, 1)]))


def test_reportlab_writes_a_pdf():
    buffer = BytesIO()
    page = canvas.Canvas(buffer)
    page.drawString(72, 720, "BriefReady")
    page.save()
    assert buffer.getvalue().startswith(b"%PDF")


def test_plotly_streamlit_and_genai_import():
    assert go.Figure().to_dict()["data"] == []
    assert streamlit.__version__
    assert genai.__version__
