# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

This is a LEONI internship platform frontend project - a web application for managing student internship applications at LEONI company. The project consists of HTML templates with Tailwind CSS styling and basic JavaScript functionality.

## Architecture

- **Frontend-only project** with static HTML templates in `frontend/templates/`
- **Templates**: Jinja2-style templates suggesting a Flask backend (not present in this repo)
- **Static assets** in `frontend/static/` including CSS, JavaScript, and images
- **Styling**: Uses Tailwind CSS (loaded via CDN) with custom CSS in `style.css`
- **JavaScript**: Minimal vanilla JS in `script.js` for basic interactions

## Key Components

### Templates Structure
- `welcom.html` - Main landing page with company information
- `login.html` - User authentication page  
- `student.html` - Student dashboard with dark mode support
- `signup_form.html`, `signup_selection.html` - Registration flow
- `offers.html` - Internship opportunities listing
- `applications.html`, `application_form.html` - Application management
- `contact.html` - Contact information page
- Department-specific pages: `dep.html`, `RH.html`, `monitor.html`

### Static Assets
- `style.css` - Custom styles with animations and responsive design
- `script.js` - Basic button interactions and page navigation
- `images/` - Company logos, factory photos, and department imagery

## Template Patterns

The templates follow consistent patterns:
- Jinja2 template syntax with `{{ url_for() }}` functions
- Common header/footer structure across pages
- Tailwind CSS classes for styling
- Flash message support for user feedback
- Responsive design with mobile-first approach

## Development Notes

- Templates expect a Flask backend with routes like `login`, `offers`, `contact`, etc.
- Uses external CDN dependencies (Tailwind CSS, Font Awesome)
- Images reference LEONI branding and factory locations
- Forms POST to Flask routes using `{{ url_for() }}` syntax
- Dark mode implementation in student dashboard
- Animation keyframes for smooth user interactions

## File Dependencies

- Templates depend on Flask's `url_for()` function for routing
- CSS references images in `static/images/` directory
- JavaScript handles basic form interactions and navigation