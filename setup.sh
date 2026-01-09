#!/bin/bash

echo "🚀 Initializing Crypto AI Automator Architecture..."

# 1. Create Directories
mkdir -p ai_research
mkdir -p content_management
mkdir -p publishers
mkdir -p dashboard/templates
mkdir -p database
mkdir -p utils

# 2. Create Root Files
touch app.py config.py requirements.txt scheduler.py

# 3. Create Module Files
# AI Research
touch ai_research/__init__.py ai_research/trend_analyzer.py \
      ai_research/news_collector.py ai_research/content_generator.py \
      ai_research/image_generator.py

# Content Management
touch content_management/__init__.py content_management/post_builder.py \
      content_management/content_formatter.py

# Publishers
touch publishers/__init__.py publishers/wordpress_poster.py \
      publishers/linkedin_publisher.py publishers/facebook_publisher.py \
      publishers/x_publisher.py publishers/instagram_publisher.py

# Dashboard
touch dashboard/routes.py \
      dashboard/templates/index.html \
      dashboard/templates/create_post.html \
      dashboard/templates/analytics.html

# Database & Utils
touch database/models.py database/db_handler.py
touch utils/logger.py utils/validators.py

echo "✅ Project structure created successfully!"
ls -R