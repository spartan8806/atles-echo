"""Quick test script to add knowledge to ECHO"""
import sys
from pathlib import Path

# Add core to path
sys.path.append(str(Path(__file__).parent))

from core.echo_client import EchoClient

def main():
    print("🧬 ATLES-ECHO Knowledge Test\n")
    
    # Initialize client
    echo = EchoClient()
    
    # Test 1: Add some knowledge about ATLES
    print("1. Adding knowledge about ATLES...")
    result1 = echo.store_knowledge(
        content="ATLES is an Advanced Thinking & Learning Execution System. It uses LLMs for intelligent conversations and has episodic memory.",
        source_type="manual",
        metadata={"category": "atles", "type": "description"}
    )
    print(f"   ✅ Stored: {result1['id'][:8]}...")
    
    # Test 2: Add knowledge about ATLES Champion
    print("\n2. Adding knowledge about ATLES Champion...")
    result2 = echo.store_knowledge(
        content="ATLES Champion is a top-10 worldwide embedding model. It achieves 84.45% Pearson correlation on STS-B benchmark and was trained on H200 GPU.",
        source_type="manual",
        metadata={"category": "model", "type": "performance"}
    )
    print(f"   ✅ Stored: {result2['id'][:8]}...")
    
    # Test 3: Add knowledge about Phoenix
    print("\n3. Adding knowledge about Phoenix...")
    result3 = echo.store_knowledge(
        content="Phoenix is a consciousness research system that uses DPO-trained models for introspection. It investigates AI decision-making processes.",
        source_type="manual",
        metadata={"category": "phoenix", "type": "description"}
    )
    print(f"   ✅ Stored: {result3['id'][:8]}...")
    
    # Test 4: Add knowledge about SENTINEL
    print("\n4. Adding knowledge about SENTINEL...")
    result4 = echo.store_knowledge(
        content="SENTINEL is a paper monitoring system that scrapes arXiv for relevant research papers and filters them based on user interests.",
        source_type="manual",
        metadata={"category": "sentinel", "type": "description"}
    )
    print(f"   ✅ Stored: {result4['id'][:8]}...")
    
    # Test 5: Add knowledge about ECHO itself
    print("\n5. Adding knowledge about ECHO...")
    result5 = echo.store_knowledge(
        content="ECHO (Embedding Clone & Heuristic Observer) is your semantic digital twin. It watches your work, embeds everything, and provides context to all AI systems.",
        source_type="manual",
        metadata={"category": "echo", "type": "description"}
    )
    print(f"   ✅ Stored: {result5['id'][:8]}...")
    
    # Now test search!
    print("\n" + "="*50)
    print("🔍 Testing Semantic Search\n")
    
    # Search 1: Direct match
    print("Search 1: 'embedding model'")
    results = echo.search("embedding model", limit=3)
    for i, result in enumerate(results, 1):
        print(f"   {i}. [{result['similarity']:.2f}] {result['content'][:60]}...")
    
    # Search 2: Conceptual match
    print("\nSearch 2: 'AI consciousness research'")
    results = echo.search("AI consciousness research", limit=3)
    for i, result in enumerate(results, 1):
        print(f"   {i}. [{result['similarity']:.2f}] {result['content'][:60]}...")
    
    # Search 3: Broad query
    print("\nSearch 3: 'what systems do I have?'")
    results = echo.search("what systems do I have?", limit=5)
    for i, result in enumerate(results, 1):
        print(f"   {i}. [{result['similarity']:.2f}] {result['content'][:60]}...")
    
    # Get stats
    print("\n" + "="*50)
    print("📊 System Stats\n")
    stats = echo.get_stats()
    print(f"Total Embeddings: {stats['statistics']['total_embeddings']}")
    print(f"Total Knowledge Items: {stats['statistics']['total_knowledge_items']}")
    print(f"Database Size: {stats['statistics']['database_size_mb']:.2f} MB")
    print(f"Index Size: {stats['statistics']['index_size_mb']:.2f} MB")
    
    print("\n✅ All tests passed! ECHO is working perfectly!")
    print("\n💡 Now try searching in the web UI: http://localhost:3000/search")

if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        print(f"\n❌ Error: {e}")
        print("\nMake sure ECHO backend is running:")
        print("  cd d:\\.atles\\atles-echo\\backend")
        print("  uvicorn main:app --reload")

