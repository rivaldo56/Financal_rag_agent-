"""
Financial RAG Application
Main Dash application with interactive UI
"""

import dash
from dash import dcc, html, Input, Output, State, callback_context
import dash_bootstrap_components as dbc
import plotly.graph_objects as go
from datetime import datetime
import base64
import io
import os
from dotenv import load_dotenv

from document_processor import DocumentProcessor
from vector_store import VectorStoreManager
from rag_system import RAGSystem
from crew_agents import FinancialAnalysisCrewAI

# Load environment variables
load_dotenv()

# Check for Google API key
if not os.getenv("GOOGLE_API_KEY"):
    print("WARNING: GOOGLE_API_KEY not found in environment variables!")
    print("Please set it in your .env file or environment.")

# Initialize components
doc_processor = DocumentProcessor()
vector_manager = VectorStoreManager()
rag_system = None
crew_system = None

# Try to load existing vector store
try:
    vector_manager.load_vectorstore()
    rag_system = RAGSystem(vector_manager)
    rag_system.initialize_qa_chain()
    crew_system = FinancialAnalysisCrewAI(rag_system)
    print("Loaded existing vector store")
except Exception as e:
    print(f"No existing vector store found: {e}")

# Initialize Dash app with Bootstrap theme
app = dash.Dash(__name__, external_stylesheets=[dbc.themes.BOOTSTRAP])
app.title = "Financial RAG Assistant"

# App layout
app.layout = dbc.Container([
    # Header
    dbc.Row([
        dbc.Col([
            html.H1("📊 Financial RAG Assistant", className="text-center mb-2"),
            html.P(
                "Upload financial documents and ask intelligent questions using AI-powered analysis",
                className="text-center text-muted mb-4"
            )
        ])
    ]),
    
    # Main content
    dbc.Row([
        # Left column - Document upload and management
        dbc.Col([
            dbc.Card([
                dbc.CardHeader(html.H4("📄 Document Management", className="mb-0")),
                dbc.CardBody([
                    # Upload section
                    html.H5("Upload Documents", className="mb-3"),
                    dcc.Upload(
                        id='upload-data',
                        children=html.Div([
                            html.I(className="bi bi-cloud-upload", style={"fontSize": "2rem"}),
                            html.Br(),
                            'Drag and Drop or ',
                            html.A('Select PDF Files')
                        ]),
                        style={
                            'width': '100%',
                            'height': '100px',
                            'lineHeight': '100px',
                            'borderWidth': '2px',
                            'borderStyle': 'dashed',
                            'borderRadius': '10px',
                            'textAlign': 'center',
                            'marginBottom': '20px',
                            'cursor': 'pointer'
                        },
                        multiple=True
                    ),
                    
                    html.Div(id='upload-status', className="mb-3"),
                    
                    # Process documents button
                    dbc.Button(
                        "🔄 Process & Index Documents",
                        id="process-btn",
                        color="primary",
                        className="w-100 mb-3"
                    ),
                    
                    html.Div(id='process-status', className="mb-3"),
                    
                    # Document statistics
                    html.Hr(),
                    html.H5("Database Statistics", className="mb-3"),
                    html.Div(id='db-stats', className="mb-3"),
                    
                    # Clear database button
                    dbc.Button(
                        "🗑️ Clear Database",
                        id="clear-btn",
                        color="danger",
                        className="w-100",
                        outline=True
                    ),
                    
                    html.Div(id='clear-status')
                ])
            ])
        ], width=4),
        
        # Right column - Query interface
        dbc.Col([
            dbc.Card([
                dbc.CardHeader(html.H4("🤖 Ask Questions", className="mb-0")),
                dbc.CardBody([
                    # Query mode selector
                    dbc.RadioItems(
                        id="query-mode",
                        options=[
                            {"label": "Quick Query (RAG Only)", "value": "quick"},
                            {"label": "Deep Analysis (CrewAI Agents)", "value": "deep"}
                        ],
                        value="quick",
                        inline=True,
                        className="mb-3"
                    ),
                    
                    # Query input
                    dbc.Textarea(
                        id="query-input",
                        placeholder="Ask a question about your financial documents...\n\nExample: What was the revenue growth in the last fiscal year?",
                        style={"height": "120px"},
                        className="mb-3"
                    ),
                    
                    # Submit button
                    dbc.Button(
                        "Submit Query",
                        id="submit-query-btn",
                        color="success",
                        className="w-100 mb-3"
                    ),
                    
                    # Loading spinner
                    dcc.Loading(
                        id="loading-query",
                        type="default",
                        children=[
                            html.Div(id='query-response', className="mb-3")
                        ]
                    ),
                    
                    # Example queries
                    html.Hr(),
                    html.H6("Example Queries:", className="mb-2"),
                    html.Div([
                        dbc.Button("Revenue Growth", id="ex-1", size="sm", color="link"),
                        dbc.Button("Key Risks", id="ex-2", size="sm", color="link"),
                        dbc.Button("Operating Expenses", id="ex-3", size="sm", color="link"),
                        dbc.Button("Cash Flow", id="ex-4", size="sm", color="link"),
                    ])
                ])
            ])
        ], width=8)
    ], className="mb-4"),
    
    # Footer
    dbc.Row([
        dbc.Col([
            html.Hr(),
            html.P(
                "Powered by Google Gemini, LangChain, CrewAI, ChromaDB, and Dash",
                className="text-center text-muted small"
            )
        ])
    ])
], fluid=True, style={"padding": "20px"})


# Callbacks
@app.callback(
    Output('upload-status', 'children'),
    Input('upload-data', 'contents'),
    State('upload-data', 'filename'),
    prevent_initial_call=True
)
def handle_upload(contents_list, filenames):
    """Handle file uploads"""
    if contents_list is None:
        return ""
    
    uploaded_files = []
    
    for contents, filename in zip(contents_list, filenames):
        try:
            # Decode and save file
            content_type, content_string = contents.split(',')
            decoded = base64.b64decode(content_string)
            
            # Save file
            filepath = doc_processor.save_uploaded_file(decoded, filename)
            uploaded_files.append(filename)
        except Exception as e:
            return dbc.Alert(f"Error uploading {filename}: {str(e)}", color="danger")
    
    return dbc.Alert(
        f"✅ Successfully uploaded {len(uploaded_files)} file(s): {', '.join(uploaded_files)}",
        color="success"
    )


@app.callback(
    Output('process-status', 'children'),
    Output('db-stats', 'children'),
    Input('process-btn', 'n_clicks'),
    prevent_initial_call=True
)
def process_documents(n_clicks):
    """Process uploaded documents and create vector store"""
    global rag_system, crew_system
    
    try:
        # Get all uploaded PDFs
        files = doc_processor.get_uploaded_files()
        
        if not files:
            return dbc.Alert("No PDF files found. Please upload documents first.", color="warning"), ""
        
        # Process all PDFs
        filepaths = [os.path.join(doc_processor.upload_dir, f) for f in files]
        chunks = doc_processor.process_multiple_pdfs(filepaths)
        
        if not chunks:
            return dbc.Alert("No content extracted from documents.", color="warning"), ""
        
        # Create vector store
        vector_manager.create_vectorstore(chunks)
        
        # Initialize RAG system
        rag_system = RAGSystem(vector_manager)
        rag_system.initialize_qa_chain()
        
        # Initialize CrewAI system
        crew_system = FinancialAnalysisCrewAI(rag_system)
        
        # Get stats
        doc_stats = doc_processor.get_document_stats(chunks)
        db_stats = vector_manager.get_collection_stats()
        
        stats_display = dbc.ListGroup([
            dbc.ListGroupItem(f"📚 Documents: {len(files)}"),
            dbc.ListGroupItem(f"📝 Chunks: {doc_stats['total_chunks']}"),
            dbc.ListGroupItem(f"💾 Vectors in DB: {db_stats['document_count']}"),
            dbc.ListGroupItem(f"📊 Avg Chunk Size: {doc_stats['avg_chunk_size']} chars")
        ])
        
        return dbc.Alert(
            f"✅ Successfully processed {len(files)} documents with {doc_stats['total_chunks']} chunks!",
            color="success"
        ), stats_display
        
    except Exception as e:
        return dbc.Alert(f"Error processing documents: {str(e)}", color="danger"), ""


@app.callback(
    Output('query-response', 'children'),
    Input('submit-query-btn', 'n_clicks'),
    Input('ex-1', 'n_clicks'),
    Input('ex-2', 'n_clicks'),
    Input('ex-3', 'n_clicks'),
    Input('ex-4', 'n_clicks'),
    State('query-input', 'value'),
    State('query-mode', 'value'),
    prevent_initial_call=True
)
def handle_query(submit_clicks, ex1, ex2, ex3, ex4, query, mode):
    """Handle query submission"""
    global rag_system, crew_system
    
    ctx = callback_context
    
    if not ctx.triggered:
        return ""
    
    # Check which button was clicked
    button_id = ctx.triggered[0]['prop_id'].split('.')[0]
    
    # Set query based on button clicked
    example_queries = {
        'ex-1': "What was the revenue growth in the last fiscal year?",
        'ex-2': "What are the main risk factors mentioned in the report?",
        'ex-3': "Summarize the operating expenses breakdown.",
        'ex-4': "Explain the cash flow situation."
    }
    
    if button_id in example_queries:
        query = example_queries[button_id]
    
    if not query or not query.strip():
        return dbc.Alert("Please enter a question.", color="warning")
    
    if rag_system is None:
        return dbc.Alert(
            "Please process documents first before querying.",
            color="warning"
        )
    
    try:
        # Execute query based on mode
        if mode == "deep" and crew_system:
            result = crew_system.analyze_query(query)
        else:
            result = rag_system.query_with_sources(query)
        
        if not result['success']:
            return dbc.Alert(f"Error: {result['answer']}", color="danger")
        
        # Format response
        response_card = dbc.Card([
            dbc.CardHeader([
                html.H5("📋 Answer", className="mb-0")
            ]),
            dbc.CardBody([
                html.P(result['answer'], style={"whiteSpace": "pre-wrap"})
            ])
        ], className="mb-3")
        
        # Format sources
        sources_list = []
        if 'sources' in result and result['sources']:
            for src in result['sources']:
                sources_list.append(
                    dbc.ListGroupItem([
                        html.Strong(f"Source {src['index']}: "),
                        html.Span(src['content']),
                        html.Br(),
                        html.Small(
                            f"From: {src['metadata'].get('source', 'Unknown')} | Page: {src['metadata'].get('page', 'N/A')}",
                            className="text-muted"
                        )
                    ])
                )
        
        sources_card = dbc.Card([
            dbc.CardHeader([
                html.H5("📚 Sources", className="mb-0")
            ]),
            dbc.CardBody([
                dbc.ListGroup(sources_list) if sources_list else html.P("No sources available", className="text-muted")
            ])
        ])
        
        return html.Div([response_card, sources_card])
        
    except Exception as e:
        return dbc.Alert(f"Error processing query: {str(e)}", color="danger")


@app.callback(
    Output('clear-status', 'children'),
    Output('db-stats', 'children', allow_duplicate=True),
    Input('clear-btn', 'n_clicks'),
    prevent_initial_call=True
)
def clear_database(n_clicks):
    """Clear the vector database"""
    global rag_system, crew_system
    
    try:
        vector_manager.delete_collection()
        doc_processor.clear_uploads()
        
        rag_system = None
        crew_system = None
        
        return dbc.Alert("✅ Database cleared successfully!", color="success"), html.P("Database empty", className="text-muted")
    except Exception as e:
        return dbc.Alert(f"Error clearing database: {str(e)}", color="danger"), ""


# Run the app
if __name__ == '__main__':
    print("\n" + "="*50)
    print("Financial RAG Application Starting...")
    print("="*50)
    print("\n📊 Open your browser and navigate to: http://localhost:8050")
    print("\n🔑 Make sure your GOOGLE_API_KEY is set in .env file\n")
    
    app.run_server(debug=True, host='0.0.0.0', port=8050)
