import json
from collections import deque, defaultdict
from fastapi import FastAPI, Form
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI()

# Add CORS middleware to allow the frontend to communicate with the backend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get('/')
def read_root():
    return {'Ping': 'Pong'}

@app.post('/pipelines/parse')
def parse_pipeline(pipeline: str = Form(...)):
    try:
        data = json.loads(pipeline)
    except Exception:
        return {'status': 'error', 'detail': 'Invalid JSON format in pipeline'}
    
    nodes = data.get('nodes', [])
    edges = data.get('edges', [])
    
    num_nodes = len(nodes)
    num_edges = len(edges)
    
    # Extract all node IDs
    node_ids = set()
    for node in nodes:
        if node.get('id'):
            node_ids.add(node.get('id'))
    for edge in edges:
        if edge.get('source'):
            node_ids.add(edge.get('source'))
        if edge.get('target'):
            node_ids.add(edge.get('target'))
            
    # Kahn's algorithm for cycle detection (DAG verification)
    adj = defaultdict(list)
    indegree = {nid: 0 for nid in node_ids}
    
    for edge in edges:
        src = edge.get('source')
        tgt = edge.get('target')
        if src and tgt:
            adj[src].append(tgt)
            indegree[tgt] += 1
            
    # Queue for vertices with 0 in-degree
    queue = deque([nid for nid in node_ids if indegree[nid] == 0])
    visited_count = 0
    
    while queue:
        curr = queue.popleft()
        visited_count += 1
        for neighbor in adj[curr]:
            indegree[neighbor] -= 1
            if indegree[neighbor] == 0:
                queue.append(neighbor)
                
    is_dag = (visited_count == len(node_ids))
    
    return {
        'num_nodes': num_nodes,
        'num_edges': num_edges,
        'is_dag': is_dag
    }

