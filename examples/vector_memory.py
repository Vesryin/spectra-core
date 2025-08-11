"""
Vector Memory Example

This example demonstrates how to use the vector memory for semantic search.
"""

import os
from dotenv import load_dotenv
from i_core import OpenAIProvider
from memory import VectorMemory, SimpleEmbedder


# Load environment variables from .env file
load_dotenv()


def main():
    """Run the vector memory example."""
    print("Spectra AI Vector Memory Example\n")
    
    # Initialize OpenAI provider for embeddings
    openai_provider = OpenAIProvider(
        api_key=os.getenv("OPENAI_API_KEY"),
        model="gpt-3.5-turbo"
    )
    
    # Initialize embedder using OpenAI's embedding model
    embedder = SimpleEmbedder(
        api_key=os.getenv("OPENAI_API_KEY"),
        model="text-embedding-ada-002"
    )
    
    # Create vector memory
    memory = VectorMemory(embedder=embedder)
    
    # Add some documents to the memory
    print("Adding documents to vector memory...")
    
    documents = [
        """Python is a high-level, interpreted, general-purpose programming language. 
        Its design philosophy emphasizes code readability with the use of significant indentation.""",
        
        """TypeScript is a programming language developed and maintained by Microsoft. 
        It is a strict syntactical superset of JavaScript and adds optional static typing to the language.""",
        
        """React is a free and open-source front-end JavaScript library for building user interfaces 
        based on components. It is maintained by Meta and a community of individual developers and companies.""",
        
        """Node.js is an open-source, cross-platform JavaScript runtime environment that executes 
        JavaScript code outside of a web browser. Node.js lets developers use JavaScript to write server-side scripting.""",
        
        """Docker is a set of platform as a service products that use OS-level virtualization to deliver 
        software in packages called containers. Containers are isolated from one another and bundle 
        their own software, libraries, and configuration files.""",
        
        """Rust is a multi-paradigm, general-purpose programming language designed for performance 
        and safety, especially safe concurrency. It is syntactically similar to C++, but can guarantee 
        memory safety by using a borrow checker to validate references."""
    ]
    
    for i, doc in enumerate(documents):
        memory.add_entry({
            "id": f"doc_{i}",
            "content": doc
        })
    
    print(f"Added {len(documents)} documents to vector memory.")
    
    # Perform semantic searches
    queries = [
        "frontend web development frameworks",
        "strongly typed languages",
        "server-side technologies",
        "containerization technologies",
        "memory safety in programming languages"
    ]
    
    print("\nPerforming semantic searches:")
    print("-" * 80)
    
    for query in queries:
        print(f"\nQuery: '{query}'")
        print("Results:")
        
        results = memory.search(query, top_k=2)
        
        for i, result in enumerate(results):
            print(f"{i+1}. [Score: {result['score']:.4f}] {result['content'][:150]}...")
    
    # Example of using vector memory with an AI provider
    print("\n" + "-" * 80)
    print("Using Vector Memory with AI Provider:")
    print("-" * 80)
    
    # User query that requires context from the vector memory
    user_query = "What are the key features of TypeScript?"
    
    # Search for relevant information
    context_results = memory.search(user_query, top_k=1)
    
    # Create a prompt with the retrieved context
    if context_results:
        context = context_results[0]["content"]
        
        # Create a prompt with the context
        system_prompt = f"""You are a helpful AI assistant. 
        Use the following context to answer the user's question:
        
        Context:
        {context}
        """
        
        # Get response from AI provider
        response = openai_provider.complete(
            system_message=system_prompt,
            user_message=user_query
        )
        
        print(f"\nQuery: '{user_query}'")
        print("\nContext used:")
        print(context)
        print("\nAI Response:")
        print(response)


if __name__ == "__main__":
    main()
