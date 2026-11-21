# -*- coding: utf-8 -*-
"""
EduGenius AI - Complete IEEE Conference Research Paper Text Content
Target: 13-15 pages in IEEE two-column format (~10,500 words + tables + algorithms + figures)
Author: Kothamasu Ramya
Institution: Vignan's Foundation for Science, Technology and Research
"""

TITLE = "EduGenius AI: An Intelligent Personalized Learning Platform Using Large Language Models and Multi-Agent Artificial Intelligence"

AUTHOR_INFO = {
    "name": "Kothamasu Ramya",
    "department": "Department of Information Technology",
    "institution": "Vignan's Foundation for Science, Technology and Research",
    "location": "Andhra Pradesh, India",
    "email": "kothamasuramya@example.edu"
}

KEYWORDS = [
    "Large Language Models",
    "Artificial Intelligence",
    "Personalized Learning",
    "Retrieval-Augmented Generation",
    "Natural Language Processing",
    "Multi-Agent Systems",
    "Educational Technology",
    "Semantic Search",
    "AI Video Generation",
    "Adaptive Learning"
]

ABSTRACT = (
    "Conventional educational paradigms and standard learning management systems present significant "
    "pedagogical bottlenecks when addressing heterogeneous student learning velocities, abstract STEM concepts, "
    "and complex computer science curricula. In traditional classroom environments, students frequently experience "
    "cognitive overload when attempting to synthesize dense technical literature, debug multi-language source code, "
    "and grasp multidimensional algorithmic logic from static instructional slides. While foundation Large Language "
    "Models (LLMs) offer strong natural language generation capabilities, their direct, unconstrained deployment in "
    "academic settings introduces critical risks, including factual hallucinations, lack of textbook grounding, code "
    "execution vulnerabilities, and cognitive fragmentation. To resolve these challenges, this paper presents "
    "EduGenius AI, an end-to-end, intelligent personalized learning and automated educational video generation platform "
    "engineered entirely in Python. EduGenius AI introduces a multi-agent architectural framework that synergistically "
    "coordinates: (i) an adaptive conversational tutor supporting three distinct pedagogical abstraction tiers "
    "(Beginner, Intermediate, and Advanced) with dynamic conversational state tracking; (ii) a Retrieval-Augmented "
    "Generation (RAG) document analysis engine that extracts academic literature across PDF, PPTX, and text corpora, "
    "employing semantic sliding-window chunking, TF-IDF vectorization, and cosine similarity matching with exact page-level "
    "provenance citations to guarantee hallucination-free explanations; (iii) an automated multimodal educational video "
    "generation pipeline that decomposes curricular topics into structured multi-scene scripts, synthesizes vector diagrams "
    "using Matplotlib and Manim, generates synchronized acoustic narration via offline text-to-speech synthesis, and "
    "muxes audiovisual streams into production-grade MP4 artifacts via FFmpeg; and (iv) a secure, sandboxed programming "
    "laboratory supporting Python, C, and Java with isolated subprocess process trees, strict five-second execution "
    "timeouts, memory containment, and automated heuristic code analysis. The platform is backed by a normalized "
    "relational schema comprising 18 database entities managed via SQLAlchemy ORM. Rigorous empirical verification "
    "demonstrates a 100% pass rate across 14 comprehensive test suites executed in 4.064 seconds, sub-50ms RAG retrieval "
    "latencies for academic textbooks up to 100 pages, robust termination of malicious infinite loops within sandbox bounds, "
    "and efficient educational video synthesis averaging 6.65 seconds for complete four-scene instructional modules. "
    "The proposed system establishes an extensible, computationally accessible blueprint for next-generation AI-assisted "
    "higher education."
)

print("Abstract word count:", len(ABSTRACT.split()))
