# AI CLI Assistant

## Overview

This is a command-line-based AI assistant capable of handling diverse queries using multiple tools and APIs. It intelligently chooses the appropriate tool based on the user's natural language input.

The assistant support:

-Weather Information: Retrieves current weather using the OpenWeatherMap API.
-Web Search: Real-time web search using Tavily API.
-PDF Summarization: Accepts local PDF files and generates concise summaries with a new summary PDF
-Mathematical Calculations: Evaluates arithmetic expressions.
-Date & Time Queries: Answers questions like "What day is it today?" or "Days until New Year's Eve?"

Assumptions and Limitations:

The assistant requires a valid internet connection for API calls (OpenAI, OpenWeather, Tavily).

Only local PDF files can be summarized.Large PDFs may not be summarized  if text exceeds model input limits.

Basic arithmetic expressions are supported.Complex symbolic math is not.

Date queries are limited to general phrases (e.g., today, New Year's Eve).

The assistant use OpenAI's LLM with tool-calling for intelligent tool selection and generates summary PDFs using ReportLab.
