/* =====================================================================
   Idioma ES / EN
   La página se escribe en español. Este archivo la traduce al inglés en el
   navegador: recorre los textos y atributos (también los de las fichas
   <template>) y los cambia usando el diccionario EN. Guarda el original de
   cada nodo para volver al español sin recargar.
   Un MutationObserver traduce lo que main.js agrega después (ventanas,
   avisos, contador de certificaciones, datos de GitHub).
   Para traducir un texto nuevo: agrégalo a EN con el texto exacto en
   español como clave.
   ===================================================================== */
(() => {
  "use strict";

  const EN = {
 "Rodrigo Alaya Cabrera · Ingeniero de Software": "Rodrigo Alaya Cabrera · Software Engineer",
 "Saltar al contenido": "Skip to content",
 "Proyectos": "Projects",
 "Certificaciones": "Certifications",
 "Contacto": "Contact",
 "Armando el estudio…": "Setting up the studio…",
 "Lima, Perú": "Lima, Peru",
 "Ingeniero de Software · Full-Stack": "Software Engineer · Full-Stack",
 "Construyo productos completos: web, móvil, backend e IoT, desplegados y funcionando. Este es mi estudio. Cada objeto es un proyecto.": "I build complete products: web, mobile, backend and IoT, deployed and running. This is my studio. Every object is a project.",
 "Pasa el cursor por el estudio y haz clic para abrir": "Hover over the studio and click to open",
 "Ver proyectos": "View projects",
 "Escríbeme": "Get in touch",
 "Probado con usuarios reales": "Tested with real users",
 "Sistema multi-tenant para clínicas veterinarias: pacientes, agenda, ventas y reportes.": "Multi-tenant system for veterinary clinics: patients, scheduling, sales and reports.",
 "Lo más reciente": "Latest",
 "Cuidado de plantas con sensores IoT, análisis por foto, asistente con IA y medallas Web3. Web, API, landing y app.": "Plant care with IoT sensors, photo analysis, an AI assistant and Web3 badges. Web, API, landing page and app.",
 "MVP completado": "MVP completed",
 "Prevención de colisiones en minería de tajo abierto con sensores IoT y alertas en tiempo real.": "Collision prevention for open-pit mining with IoT sensors and real-time alerts.",
 "Web y app móvil para dividir los gastos del hogar según el ingreso de cada miembro.": "Web and mobile app that splits household expenses according to each member's income.",
 "Simulador de crédito hipotecario para inmobiliarias: método francés, Bono Techo Propio, VAN y TIR. Hice el frontend y el backend.": "Mortgage simulator for real estate agencies: French amortization, Techo Propio bonus, NPV and IRR. I built the frontend and the backend.",
 "Alquiler de bicicletas entre personas, construido en microservicios y configurado en Azure.": "Peer-to-peer bike rental, built with microservices and configured on Azure.",
 "App que conecta viajeros con agencias de turismo locales: búsqueda, reservas, consultas y reseñas.": "App that connects travelers with local tour agencies: search, bookings, inquiries and reviews.",
 "Marketplace P2P para alquilar herramientas, con pagos en garantía y puntaje de confianza.": "P2P marketplace for renting tools, with escrow payments and a trust score.",
 "Landing de un pisco de Ica contada con scroll, objetos 3D y animación.": "Landing page for a pisco from Ica, told through scroll, 3D objects and animation.",
 "Landing para una consultora de software, con configurador de proyecto.": "Landing page for a software consultancy, with a project configurator.",
 "Startup de cuidado de plantas: diagnóstico, guías de cultivo y comunidad.": "Plant care startup: diagnosis, growing guides and community.",
 "Practica mecanografía con la letra de la canción que estás escuchando.": "Practice typing with the lyrics of the song you're listening to.",
 "Clustering DBSCAN sobre incidentes de seguridad urbana · Python": "DBSCAN clustering on urban security incidents · Python",
 "Del primer MVP a usuarios reales": "From the first MVP to real users",
 "Primero, contar historias": "First, telling stories",
 "En Move Now hice campañas y videos para marcas. Ahí aprendí a pensar primero en quién recibe el mensaje, y lo sigo aplicando a cada interfaz.": "At Move Now I made campaigns and videos for brands. That's where I learned to think first about who receives the message, and I still apply it to every interface.",
 "Productos de punta a punta": "End-to-end products",
 "Split Easy, EasyHouse y TripMatch: web, móvil y backend en el mismo ciclo, hasta completar cada MVP.": "Split Easy, EasyHouse and TripMatch: web, mobile and backend in the same cycle, until each MVP was complete.",
 "Ver EasyHouse": "See EasyHouse",
 "Dividir para escalar": "Split to scale",
 "BikeShare pasó de monolito a microservicios con Spring Cloud, gateway y Eureka, configurado en Azure.": "BikeShare went from a monolith to microservices with Spring Cloud, a gateway and Eureka, configured on Azure.",
 "Ver BikeShare": "See BikeShare",
 "Usuarios reales": "Real users",
 "SIVET llegó a producto terminado y se probó con usuarios reales: pacientes, agenda, ventas y reportes para clínicas veterinarias.": "SIVET became a finished product and was tested with real users: patients, scheduling, sales and reports for veterinary clinics.",
 "Ver SIVET": "See SIVET",
 "Software que toca el mundo físico": "Software that touches the physical world",
 "MineGuard une nodos ESP32, un wearable y un centro de control para evitar colisiones en minería.": "MineGuard connects ESP32 nodes, a wearable and a control center to prevent collisions in mining.",
 "Ver MineGuard": "See MineGuard",
 "Mi propio producto": "My own product",
 "Prezto, un marketplace para alquilar herramientas entre vecinos. Lo diseño, lo programo y lo dirijo.": "Prezto, a marketplace for renting tools between neighbors. I design it, build it and lead it.",
 "Ver Prezto": "See Prezto",
 "Lo siguiente": "What's next",
 "Tu proyecto.": "Your project.",
 "Hablemos": "Let's talk",
 "Stack y arquitectura": "Stack and architecture",
 "Así se conectan las piezas en lo que construyo. Elige un dominio y mira en qué capa vive y en qué proyectos lo usé.": "This is how the pieces connect in what I build. Pick a domain and see which layer it lives in and which projects I used it in.",
 "Todo": "All",
 "Cloud y datos": "Cloud and data",
 "Clientes": "Clients",
 "Three.js · este portafolio": "Three.js · this portfolio",
 "ESP32 · sensores": "ESP32 · sensors",
 "API y seguridad": "API and security",
 "Servicios": "Services",
 "IA con Gemini · Web3": "AI with Gemini · Web3",
 "Contextos acotados (DDD)": "Bounded contexts (DDD)",
 "Datos": "Data",
 "MongoDB (certificado)": "MongoDB (certified)",
 "Infraestructura": "Infrastructure",
 "Wokwi · simulación": "Wokwi · simulation",
 "Lo usé en": "Used in",
 "De la arquitectura a producción": "From architecture to production",
 "Proyectos construidos": "Projects built",
 "MVP completados": "MVPs completed",
 "Producto probado con usuarios reales": "Product tested with real users",
 "Nubes donde desplegué": "Clouds I've deployed to",
 "Arquitectura primero": "Architecture first",
 "Separo el dominio en contextos, defino los contratos de la API y decido qué vive en cada servicio antes de dibujar pantallas. MineGuard se organizó así, por contextos.": "I split the domain into contexts, define the API contracts and decide what lives in each service before drawing screens. MineGuard was organized this way, by contexts.",
 "MVP que se puede usar": "An MVP you can actually use",
 "Un flujo completo de punta a punta, no maquetas sueltas. Así cerré MineGuard, Split Easy, EasyHouse, BikeShare y TripMatch.": "A complete end-to-end flow, not loose mockups. That's how I closed MineGuard, Split Easy, EasyHouse, BikeShare and TripMatch.",
 "Probar con personas reales": "Testing with real people",
 "SIVET pasó por usuarios reales de una clínica veterinaria. Lo que dicen al usarlo pesa más que cualquier suposición del equipo.": "SIVET went through real users at a veterinary clinic. What they say while using it outweighs any assumption the team makes.",
 "Desplegar y sostener": "Deploy and sustain",
 "Contenedores, variables de entorno y despliegue en Render, Azure o Netlify. Microservicios cuando el problema lo pide, como en BikeShare.": "Containers, environment variables and deployment on Render, Azure or Netlify. Microservices when the problem calls for it, as in BikeShare.",
 "Experiencia": "Experience",
 "Fundador y Full-Stack · Prezto": "Founder and Full-Stack · Prezto",
 "Producto propio de punta a punta: app Android, backend y reglas de negocio en el servidor.": "My own product end to end: Android app, backend and server-side business rules.",
 "Desarrollador IoT y Full-Stack · Vertex (MineGuard)": "IoT and Full-Stack Developer · Vertex (MineGuard)",
 "Equipo de 7. Vistas del supervisor y del conductor, nodos ESP32 y arquitectura por contextos.": "Team of 7. Supervisor and driver views, ESP32 nodes and context-based architecture.",
 "SIVET probado con usuarios reales; MVP completos de Split Easy, EasyHouse y BikeShare (microservicios en Azure). Web, móvil y backend, desplegados en Render, Netlify y Azure.": "SIVET tested with real users; complete MVPs of Split Easy, EasyHouse and BikeShare (microservices on Azure). Web, mobile and backend, deployed on Render, Netlify and Azure.",
 "Encargado de publicidad · Move Now": "Advertising Lead · Move Now",
 "Campañas, venta de espacios y producción de videos para marcas.": "Campaigns, ad space sales and video production for brands.",
 "Formación": "Education",
 "Ingeniería de Software": "Software Engineering",
 "24 certificaciones verificables ↓": "24 verifiable certifications ↓",
 "credenciales verificables en cuatro frentes. Cada una tiene su ID; cópialo o ábrelo para comprobarla.": "verifiable credentials across four areas. Each one has its ID; copy it or open it to verify.",
 "Todas": "All",
 "IA & Cloud": "AI & Cloud",
 "Producto & Agilidad": "Product & Agility",
 "Ciberseguridad & Infraestructura": "Cybersecurity & Infrastructure",
 "Datos, Negocios & Liderazgo": "Data, Business & Leadership",
 "Todos los años": "All years",
 "Modelos de lenguaje, IA responsable y diseño de instrucciones para agentes en Google Cloud. La base para construir funciones con IA que se puedan explicar y auditar.": "Language models, responsible AI and prompt design for agents on Google Cloud. The foundation for building AI features that can be explained and audited.",
 "De la hipótesis al producto: gestión de producto digital, analítica, design thinking y Scrum a escala de equipos de equipos.": "From hypothesis to product: digital product management, analytics, design thinking and Scrum scaled to teams of teams.",
 "Defensa de sistemas, administración de servidores y servicios de infraestructura de TI. Lo que sostiene a un producto cuando ya tiene usuarios.": "Systems defense, server administration and IT infrastructure services. What keeps a product running once it has users.",
 "Datos con MongoDB y Excel avanzado, transformación digital, negocios internacionales y cómo motivar a un equipo.": "Data with MongoDB and advanced Excel, digital transformation, international business and how to motivate a team.",
 "Introducción a los modelos de lenguaje grandes": "Introduction to Large Language Models",
 "Introducción a la IA responsable": "Introduction to Responsible AI",
 "Diseño de instrucciones en Agent Platform": "Prompt Design in Agent Platform",
 "IA responsable: Aplica los principios de la IA con Google Cloud": "Responsible AI: Applying AI Principles with Google Cloud",
 "Verificar": "Verify",
 "Transformación digital": "Digital Transformation",
 "No hay certificaciones con ese filtro.": "No certifications match that filter.",
 "Ver todas": "See all",
 "Construyamos algo que llegue a producción.": "Let's build something that makes it to production.",
 "Copiar correo": "Copy email",
 "Descargar CV": "Download CV",
 "Hecho a mano con HTML, CSS, JavaScript y Three.js": "Handmade with HTML, CSS, JavaScript and Three.js",
 "Lima, Perú · Ingeniero de Software Full-Stack": "Lima, Peru · Full-Stack Software Engineer",
 "Hola, soy Rodrigo": "Hi, I'm Rodrigo",
 "Lo que hago.": "What I do.",
 "Construyo productos completos de punta a punta: la interfaz web y móvil, la API, el modelo de datos y el despliegue. Me gusta que lo que escribo llegue a producción y lo use gente real, como SIVET, que ya se probó con usuarios reales.": "I build complete products end to end: the web and mobile interface, the API, the data model and the deployment. I like what I write to reach production and be used by real people, like SIVET, which has already been tested with real users.",
 "Cómo pienso.": "How I think.",
 "Combino un frontend cuidado (Angular, Vue, Kotlin, Flutter) con un backend sólido (Spring Boot, C# .NET) y bases de datos bien modeladas. Diseño con arquitectura de microservicios, documento con el modelo C4 y BPMN, y trabajo con Scrum y PMBOK para entregar valor en cada sprint.": "I combine a polished frontend (Angular, Vue, Kotlin, Flutter) with a solid backend (Spring Boot, C# .NET) and well-modeled databases. I design with microservices, document with the C4 model and BPMN, and work with Scrum and PMBOK to deliver value every sprint.",
 "Mi método.": "My method.",
 "Investigarlo, dominarlo y lanzarlo. Cuando no conozco una herramienta, la investigo hasta dominarla. Así llegué a modelar en Blender las escenas 3D de mis landings o a montar microservicios con Eureka y Docker en Azure.": "Research it, master it and ship it. When I don't know a tool, I research it until I master it. That's how I ended up modeling the 3D scenes of my landing pages in Blender and setting up microservices with Eureka and Docker on Azure.",
 "Enfoque": "Focus",
 "Arquitecturas escalables, código limpio y valor de negocio": "Scalable architectures, clean code and business value",
 "Arquitectura y calidad": "Architecture and quality",
 "Microservicios · Modelo C4 · BPMN · Pruebas unitarias con NUnit · Ciclo PDCA": "Microservices · C4 model · BPMN · Unit testing with NUnit · PDCA cycle",
 "Mi GitHub, en vivo": "My GitHub, live",
 "repositorios públicos": "public repositories",
 "contribuciones en el último año": "contributions in the last year",
 "lenguajes principales": "main languages",
 "programando en GitHub desde": "coding on GitHub since",
 "Lenguajes en mis repositorios": "Languages in my repositories",
 "En lo que estuve trabajando": "What I've been working on",
 "Lo que dice mi GitHub de mí": "What my GitHub says about me",
 "Separo bien las capas.": "I keep the layers apart.",
 "Casi todos mis productos tienen un repositorio para el cliente y otro para la API:": "Almost every product of mine has one repository for the client and another for the API:",
 "Trabajo en equipo con pull requests.": "I work in teams through pull requests.",
 "Tengo el logro Pull Shark ×3 por PR fusionados, además de YOLO y Quickdraw. Muchos proyectos viven en organizaciones de equipo como Vertex (MineGuard), EasyHouse-Finanzas, upc-si657-bikeshare y Xplora (TripMatch).": "I have the Pull Shark ×3 achievement for merged PRs, plus YOLO and Quickdraw. Many projects live in team organizations such as Vertex (MineGuard), EasyHouse-Finanzas, upc-si657-bikeshare and Xplora (TripMatch).",
 "Publico lo que hago.": "I ship what I build.",
 "Mis landings (Cuatro Mineros, MineGuard, Meca Paws) están desplegadas con GitHub Pages; las APIs, en Render o Azure, y los frontends, en Netlify.": "My landing pages (Cuatro Mineros, MineGuard, Meca Paws) are deployed with GitHub Pages; the APIs on Render or Azure, and the frontends on Netlify.",
 "Toco muchos lenguajes, con criterio.": "Many languages, chosen with judgment.",
 "TypeScript y Angular para web, Kotlin para Android y backend, Java con Spring Boot y C# con .NET para APIs, y SQL en PostgreSQL, MySQL y MongoDB.": "TypeScript and Angular for web, Kotlin for Android and backend, Java with Spring Boot and C# with .NET for APIs, and SQL on PostgreSQL, MySQL and MongoDB.",
 "Stack que aparece en mi perfil": "Stack listed on my profile",
 "El número de contribuciones viene de mi perfil (diciembre de 2026). Lo demás se pide a la API pública de GitHub al abrir esta ventana.": "The contribution count comes from my profile (December 2026). Everything else is requested from the public GitHub API when this window opens.",
 "Diciembre 2026 · Lo más reciente · Web, API, landing y app móvil": "December 2026 · Latest · Web, API, landing page and mobile app",
 "Problema.": "Problem.",
 "Muchas plantas de casa se pierden por un riego olvidado o porque nadie sabe leer qué les pasa a sus hojas. PlantSync junta en un solo lugar sensores, recordatorios e inteligencia artificial para cuidarlas.": "Many houseplants die from a forgotten watering or because nobody knows how to read what is happening to their leaves. PlantSync brings sensors, reminders and artificial intelligence together in one place to care for them.",
 "Lo que hice.": "What I did.",
 "Avancé las cuatro piezas del producto. La web en Vue 3 y TypeScript con PrimeVue y Pinia. La API en Spring Boot 3.5 con Java 21, organizada como monolito modular con contextos de IAM, perfiles, plantas, IoT, cuidados, guías, IA y recompensas. La landing bilingüe en HTML, CSS y JavaScript. Y la app móvil en Flutter.": "I moved all four pieces of the product forward. The web app in Vue 3 and TypeScript with PrimeVue and Pinia. The API in Spring Boot 3.5 with Java 21, organized as a modular monolith with contexts for IAM, profiles, plants, IoT, care, guides, AI and rewards. The bilingual landing page in HTML, CSS and JavaScript. And the mobile app in Flutter.",
 "Qué hace.": "What it does.",
 "Registras tus plantas, programas sus cuidados y vinculas un nodo IoT que envía humedad y temperatura. Puedes subir una foto para analizar su salud y conversar con un asistente con Gemini que propone acciones que tú confirmas. Si cuidas bien tu planta 30 días, ganas una medalla verde en Ethereum Sepolia firmando con tu billetera.": "You register your plants, schedule their care and link an IoT node that sends humidity and temperature. You can upload a photo to analyze their health and chat with a Gemini assistant that proposes actions you confirm. Take good care of your plant for 30 days and you earn a green badge on Ethereum Sepolia by signing with your wallet.",
 "Calidad y despliegue.": "Quality and deployment.",
 "Migraciones con Flyway, pruebas con Vitest, JUnit y JaCoCo, y verificación en GitHub Actions. La web va en Netlify, la API en Render con Docker y la base MySQL en Aiven.": "Migrations with Flyway, tests with Vitest, JUnit and JaCoCo, and checks on GitHub Actions. The web app runs on Netlify, the API on Render with Docker and the MySQL database on Aiven.",
 "Equipo": "Team",
 "NaturaTech · 4 personas": "NaturaTech · 4 people",
 "Informe ↗": "Report ↗",
 "Las capturas de la web son del recorrido de demostración con datos de ejemplo. Las de la app móvil son del diseño incluido en el informe.": "The web screenshots come from the demo tour with sample data. The mobile ones come from the design included in the report.",
 "Producto terminado · probado con usuarios reales · Full-Stack": "Finished product · tested with real users · Full-Stack",
 "Las veterinarias pequeñas llevan pacientes, citas y ventas en cuadernos y hojas sueltas.": "Small veterinary clinics keep patients, appointments and sales in notebooks and loose sheets.",
 "El sistema completo: frontend en Angular 20 con Signals y backend en Spring Boot 4 con Java 21. Cada clínica es un tenant aislado: el backend toma su": "The complete system: frontend in Angular 20 with Signals and backend in Spring Boot 4 with Java 21. Each clinic is an isolated tenant: the backend takes its",
 "del JWT y filtra cada consulta, así el cliente nunca lo envía. Contraseñas con BCrypt, IDs UUID, recetas en PDF y reportes en Excel.": "from the JWT and filters every query, so the client never sends it. Passwords with BCrypt, UUID IDs, PDF prescriptions and Excel reports.",
 "Resultado.": "Result.",
 "Producto terminado y probado con usuarios reales, con la API desplegada en Render con Docker.": "Finished product tested with real users, with the API deployed on Render with Docker.",
 "Capturas con los datos de demostración del repositorio.": "Screenshots with the repository's demo data.",
 "2025 · MVP completado · Startup Xplora (equipo de 5)": "2025 · MVP completed · Startup Xplora (team of 5)",
 "Los viajeros no encuentran experiencias auténticas y confiables, y las agencias locales no tienen herramientas digitales para mostrarse y gestionar reservas frente a las grandes plataformas.": "Travelers can't find authentic, trustworthy experiences, and local agencies lack digital tools to showcase themselves and manage bookings against the big platforms.",
 "Entrevistas con turistas y agencias para levantar requisitos, y los diagramas de clases por bounded context con Domain-Driven Design. En el backend escribí los escenarios BDD de registro, edición de experiencias, confirmación de reservas, historial de consultas y reseñas con su promedio, más las pruebas del servicio de reseñas.": "Interviews with tourists and agencies to gather requirements, and class diagrams per bounded context with Domain-Driven Design. On the backend I wrote the BDD scenarios for sign-up, experience editing, booking confirmation, inquiry history and reviews with their average, plus the tests for the review service.",
 "MVP con seis bounded contexts (IAM, perfiles, experiencias, reservas, consultas y reseñas), app móvil para turistas y agencias, landing publicada y API desplegada en Render.": "MVP with six bounded contexts (IAM, profiles, experiences, bookings, inquiries and reviews), a mobile app for tourists and agencies, a published landing page and an API deployed on Render.",
 "Informe del MVP ↗": "MVP report ↗",
 "Pantallas tomadas de los mockups del informe del MVP.": "Screens taken from the MVP report mockups.",
 "2025 · MVP completado · Frontend y backend": "2025 · MVP completed · Frontend and backend",
 "En una caseta de ventas, explicar un crédito hipotecario MiVivienda es lento y poco transparente: tasas, periodos de gracia y bonos se calculan a mano.": "At a sales booth, explaining a MiVivienda mortgage is slow and not very transparent: rates, grace periods and bonuses are calculated by hand.",
 "El frontend y el backend. En Angular 20, el flujo del simulador por pasos, el dashboard, clientes, inmuebles y reportes en PDF. En C# .NET, la API que calcula el cronograma con el método francés, convierte tasas nominales y efectivas, aplica periodos de gracia total o parcial y el Bono Techo Propio, y obtiene VAN y TIR según los lineamientos de la SBS.": "The frontend and the backend. In Angular 20, the step-by-step simulator flow, the dashboard, clients, properties and PDF reports. In C# .NET, the API that computes the payment schedule with the French method, converts nominal and effective rates, applies total or partial grace periods and the Techo Propio bonus, and calculates NPV and IRR following SBS guidelines.",
 "MVP completo: simulación en soles o dólares, de punta a punta, para asesores inmobiliarios.": "Complete MVP: simulations in soles or dollars, end to end, for real estate advisors.",
 "Capturas del frontend compilado desde el repositorio, sin datos del servidor.": "Screenshots of the frontend built from the repository, without server data.",
 "2025 · MVP completado · Microservicios en Azure": "2025 · MVP completed · Microservices on Azure",
 "Personas que tienen bicicletas paradas las alquilan a quienes las necesitan en la ciudad, con reservas, mapa, reseñas y soporte.": "People with idle bikes rent them to those who need them in the city, with bookings, a map, reviews and support.",
 "Cómo está hecho.": "How it's built.",
 "Microservicios con Spring Cloud: un API Gateway, un servidor de descubrimiento Eureka y cinco servicios independientes (identidad, catálogo, reservas, reseñas y soporte), cada uno con su propia base de datos PostgreSQL. Todo se levanta con Docker y quedó configurado en Azure. El frontend en Angular separa las vistas del dueño y del arrendatario.": "Microservices with Spring Cloud: an API Gateway, a Eureka discovery server and five independent services (identity, catalog, bookings, reviews and support), each with its own PostgreSQL database. Everything runs with Docker and is configured on Azure. The Angular frontend separates the owner and renter views.",
 "MVP completo. Antes lo había construido como monolito; esta versión lo divide en servicios que se despliegan y escalan por separado.": "Complete MVP. I first built it as a monolith; this version splits it into services that are deployed and scaled independently.",
 "Microservicios ↗": "Microservices ↗",
 "Versión monolito ↗": "Monolith version ↗",
 "2026 · MVP completado · Equipo Vertex (7 personas)": "2026 · MVP completed · Team Vertex (7 people)",
 "En minas de tajo abierto, camiones autónomos y vehículos livianos comparten rutas, y avisar por radio llega tarde.": "In open-pit mines, autonomous trucks and light vehicles share routes, and radio warnings arrive too late.",
 "Una malla de seguridad digital: nodos ESP32 con sensor ultrasónico en la ruta y un wearable con botón de pánico alertan al conductor y al centro de control. En el sprint 3 hice la vista de desempeño del conductor, el ingreso del supervisor, la edición de conductores y la validación de vehículo detenido antes de cerrar sesión.": "A digital safety mesh: ESP32 nodes with an ultrasonic sensor along the route and a wearable with a panic button alert the driver and the control center. In sprint 3 I built the driver performance view, the supervisor login, driver editing and the stopped-vehicle check before logging out.",
 "Landing y app web desplegadas, con servicios en Render.": "Landing page and web app deployed, with services on Render.",
 "ESP32 · Wokwi · DDD · Modelo C4 · Render · Netlify": "ESP32 · Wokwi · DDD · C4 model · Render · Netlify",
 "Diciembre 2026 · Diseño y desarrollo": "December 2026 · Design and development",
 "Reto.": "Challenge.",
 "Contar la historia de un pisco 100% Quebranta de Ica: la memoria minera, el valle y el oficio.": "Telling the story of a 100% Quebranta pisco from Ica: the mining heritage, the valley and the craft.",
 "Diseño y desarrollo de la landing con narrativa de scroll en GSAP, ScrollTrigger y Lenis. Modelé en Blender los objetos 3D y la escena del producto. Incluye control de edad, versión en inglés y SEO.": "Design and development of the landing page with scroll storytelling in GSAP, ScrollTrigger and Lenis. I modeled the 3D objects and the product scene in Blender. Includes an age gate, an English version and SEO.",
 "Repositorio ↗": "Repository ↗",
 "2025 · MVP completado · Full-Stack y UI/UX": "2025 · MVP completed · Full-Stack and UI/UX",
 "Dividir los gastos de una casa en partes iguales no es justo cuando cada miembro gana distinto.": "Splitting a household's expenses equally isn't fair when each member earns differently.",
 "El diseño de la interfaz y la lógica del backend que reparte cada cuenta en proporción al ingreso declarado, más sesiones y seguridad. Hay versión web y app Android.": "The interface design and the backend logic that splits each bill in proportion to declared income, plus sessions and security. There is a web version and an Android app.",
 "API en Render y frontend en Netlify.": "API on Render and frontend on Netlify.",
 "2026 — en desarrollo · Fundador, PM y Full-Stack": "2026 — in development · Founder, PM and Full-Stack",
 "Herramientas que pasan meses guardadas, y personas que las necesitan por un día. Prezto las conecta con pagos en garantía (escrow) y un puntaje de confianza.": "Tools that sit in storage for months, and people who need them for a day. Prezto connects them with escrow payments and a trust score.",
 "App Android en Kotlin con Jetpack Compose, Hilt y Clean Architecture + DDD. Backend en Spring Boot 3.5 con Kotlin, PostgreSQL 16 con PostGIS para buscar por cercanía y una restricción que impide reservar la misma herramienta dos veces. Todas las reglas (cotización, garantía, TrustScore) se imponen en el servidor.": "Android app in Kotlin with Jetpack Compose, Hilt and Clean Architecture + DDD. Backend in Spring Boot 3.5 with Kotlin, PostgreSQL 16 with PostGIS for proximity search and a constraint that prevents booking the same tool twice. Every rule (quotes, escrow, TrustScore) is enforced on the server.",
 "Landing": "Landing page",
 "Landing para una consultora de software End-to-End: servicios, metodología y un configurador de arquitectura para pedir una propuesta.": "Landing page for an end-to-end software consultancy: services, methodology and an architecture configurator to request a proposal.",
 "2025 · UX y landing": "2025 · UX and landing page",
 "Landing, prototipos móviles y artefactos UX para una startup de cuidado de plantas: diagnóstico, guías de cultivo y comunidad.": "Landing page, mobile prototypes and UX artifacts for a plant care startup: diagnosis, growing guides and community.",
 "Proyecto personal": "Personal project",
 "Pega un enlace de YouTube y escribe la letra de la canción mientras suena; si te equivocas de tecla, no avanza. Busca letras sincronizadas en LRCLIB y acepta playlists.": "Paste a YouTube link and type the song's lyrics while it plays; hit the wrong key and it won't advance. It finds synced lyrics on LRCLIB and accepts playlists.",
 "Rodrigo Alaya Cabrera, Ingeniero de Software Full-Stack en Lima. Proyectos reales: SIVET, TripMatch, MineGuard, Cuatro Mineros, Split Easy y Prezto.": "Rodrigo Alaya Cabrera, Full-Stack Software Engineer in Lima. Real projects: SIVET, TripMatch, MineGuard, Cuatro Mineros, Split Easy and Prezto.",
 "Rodrigo Alaya, inicio": "Rodrigo Alaya, home",
 "Secciones": "Sections",
 "Cambiar a modo claro": "Switch to light mode",
 "Estudio 3D interactivo con mis proyectos. También están listados abajo.": "Interactive 3D studio with my projects. They are also listed below.",
 "Dominios": "Domains",
 "Filtrar por especialidad": "Filter by specialty",
 "Filtrar por año": "Filter by year",
 "Bloques": "Blocks",
 "Correo copiado": "Email copied",
 "Figura 3D de Rodrigo saludando, con camisa marrón y lentes de sol sobre la cabeza": "3D figure of Rodrigo waving, with a brown shirt and sunglasses on his head",
 "Acciones rápidas": "Quick actions",
 "Cerrar": "Close",
 "Mi versión en figura 3D saludando frente a mi escritorio con tres monitores llenos de código y el logo de GitHub en neón": "My 3D figure waving in front of my desk with three monitors full of code and a neon GitHub logo",
 "Vista general de la web de PlantSync: saludo, resumen de plantas, cuidados pendientes y próximo logro": "PlantSync web overview: greeting, plant summary, pending care and next achievement",
 "Colección de plantas con humedad, luz y temperatura de cada una": "Plant collection with each plant's humidity, light and temperature",
 "Análisis de salud de una planta a partir de una foto": "Plant health analysis from a photo",
 "Asistente de cultivo que propone acciones con confirmación": "Growing assistant that proposes actions for confirmation",
 "Landing de PlantSync: Let nature grow. Let AI take care.": "PlantSync landing page: Let nature grow. Let AI take care.",
 "Sección de funciones de la landing: diagnóstico por foto, agente con sensores y recompensas Web3": "Landing page features section: photo diagnosis, sensor agent and Web3 rewards",
 "Diseño de la app móvil: mis plantas, detalle de la Monstera y cuidados": "Mobile app design: my plants, Monstera detail and care",
 "Dashboard de SIVET con ingresos del día, flujo de pacientes y métodos de pago": "SIVET dashboard with daily revenue, patient flow and payment methods",
 "Punto de venta de SIVET": "SIVET point of sale",
 "Lista de pacientes de SIVET": "SIVET patient list",
 "Pantallas de TripMatch: inicio del turista, búsqueda, detalle de experiencia y panel de reservas de la agencia": "TripMatch screens: tourist home, search, experience detail and agency bookings panel",
 "Landing de TripMatch: Where travel meets digital ease": "TripMatch landing page: Where travel meets digital ease",
 "Simulador de crédito de EasyHouse: parámetros, moneda, tipo de tasa, periodo de gracia y Bono Techo Propio": "EasyHouse credit simulator: parameters, currency, rate type, grace period and Techo Propio bonus",
 "Dashboard de EasyHouse con indicadores y tasa MiVivienda": "EasyHouse dashboard with indicators and the MiVivienda rate",
 "Ingreso a EasyHouse": "EasyHouse login",
 "Pantalla de ingreso de BikeShare": "BikeShare login screen",
 "Centro de Control Operativo de MineGuard": "MineGuard Operations Control Center",
 "Simulación del nodo de proximidad con ESP32 y HC-SR04": "Proximity node simulation with ESP32 and HC-SR04",
 "Simulación del wearable del conductor con botón de pánico": "Driver wearable simulation with a panic button",
 "Landing de MineGuard: Digital Safety Mesh": "MineGuard landing page: Digital Safety Mesh",
 "Portada de la landing de Cuatro Mineros": "Cuatro Mineros landing page cover",
 "Sección El silencio de la roca": "\"El silencio de la roca\" section",
 "Mapa en relieve de Ica": "Relief map of Ica",
 "Landing de Split Easy": "Split Easy landing page",
 "Swagger de la API de Split Easy": "Split Easy API in Swagger",
 "Logo de Prezto": "Prezto logo",
 "Landing de NovaCode": "NovaCode landing page",
 "Landing de Greeni": "Greeni landing page",
 "Cambiar a modo oscuro": "Switch to dark mode",
 "SIVET · gestión para veterinarias": "SIVET · veterinary clinic management",
 "Sobre mí · quién soy y mi GitHub": "About me · who I am and my GitHub",
 "Prezto · marketplace P2P (Kotlin)": "Prezto · P2P marketplace (Kotlin)",
 "Lámpara · cambia día / noche": "Lamp · switch day / night",
 "MineGuard · IoT para minería": "MineGuard · IoT for mining",
 "Cuatro Mineros · pisco de Ica": "Cuatro Mineros · pisco from Ica",
 "Split Easy · API en Spring Boot": "Split Easy · Spring Boot API",
 "PlantSync · plantas con IA e IoT": "PlantSync · plants with AI and IoT",
 "Greeni · cuidado de plantas": "Greeni · plant care",
 "BikeShare · microservicios en Azure": "BikeShare · microservices on Azure",
 "EasyHouse · simulador hipotecario": "EasyHouse · mortgage simulator",
 "TripMatch · viajes con agencias locales": "TripMatch · trips with local agencies",
 "Trayectoria y certificaciones": "Career and certifications",
 "Un cuadro especial · Vane y Rodri": "A special frame · Vane and Rodri",
 "Dale unos clics": "Give it a few clicks",
 "Meca Paws · mecanografía con música": "Meca Paws · typing to music",
 "Sobre mí": "About me",
 "Clic para abrir": "Click to open",
 "Clic para cambiar": "Click to switch",
 "Clic para ir": "Click to go",
 "Toca un objeto del estudio para abrirlo": "Tap an object in the studio to open it",
 "No se pudo copiar": "Couldn't copy",
 "Datos en vivo de api.github.com": "Live data from api.github.com",
 "Sin conexión con GitHub: muestro los datos del 14 de diciembre de 2026": "No connection to GitHub: showing data from December 14, 2026",
 "Cuatro Mineros · landing": "Cuatro Mineros · landing page",
 "MineGuard · landing": "MineGuard · landing page",
 "NovaCode · landing": "NovaCode · landing page",
 "CV en español": "CV in Spanish",
 "CV en inglés": "CV in English",
 "Elegir idioma del CV": "Choose the CV language",
 "Cambiar idioma": "Change language",
 "Idioma": "Language"
};

  const MES = { ene: "Jan", feb: "Feb", mar: "Mar", abr: "Apr", may: "May", jun: "Jun", jul: "Jul", ago: "Aug", sep: "Sep", sept: "Sep", oct: "Oct", nov: "Nov", dic: "Dec" };
  const PATTERNS = [
    [/^Mostrando (\d+) de (\d+)$/, "Showing $1 of $2"],
    [/^Copiar ID de credencial (.+)$/, "Copy credential ID $1"],
    [/^ID (.+) copiado$/, "ID $1 copied"],
    [/^(ene|feb|mar|abr|may|jun|jul|ago|sept?|oct|nov|dic)\. (\d{4})$/, (_, m, y) => MES[m] + " " + y],
  ];

  const root = document.documentElement;
  const ATTRS = ["aria-label", "alt", "title", "placeholder", "data-copy-label"];
  const SKIP = new Set(["SCRIPT", "STYLE", "NOSCRIPT", "CODE", "svg"]);
  // El nombre animado letra por letra no se traduce (cada letra es un nodo)
  const skipEl = (n) => SKIP.has(n.tagName) || n.hasAttribute("data-split-letters") || n.hasAttribute("data-i18n-skip");
  const origText = new WeakMap(); // nodo de texto → texto original
  const origAttr = new WeakMap(); // elemento → { atributo: texto original }
  let lang = "es";

  const norm = (s) => s.replace(/\s+/g, " ").trim();
  function toEn(s) {
    const k = norm(s);
    if (!k) return null;
    if (Object.prototype.hasOwnProperty.call(EN, k)) return EN[k];
    for (const [re, rep] of PATTERNS) if (re.test(k)) return k.replace(re, rep);
    return null;
  }
  const t = (s) => (lang === "en" ? toEn(s) || s : s);

  function doText(n) {
    const cur = n.nodeValue;
    if (lang === "en") {
      const en = toEn(cur);
      if (en == null) return;
      origText.set(n, cur);
      const v = cur.match(/^\s*/)[0] + en + cur.match(/\s*$/)[0];
      if (v !== cur) n.nodeValue = v;
    } else if (origText.has(n)) {
      const o = origText.get(n);
      origText.delete(n);
      if (norm(cur) === toEn(o)) n.nodeValue = o; // solo si nadie lo cambió después
    }
  }

  function doAttrs(el) {
    for (const a of ATTRS) {
      if (!el.hasAttribute(a)) continue;
      const cur = el.getAttribute(a);
      let store = origAttr.get(el);
      if (lang === "en") {
        const en = toEn(cur);
        if (en == null) continue;
        if (!store) origAttr.set(el, (store = {}));
        store[a] = cur;
        if (en !== cur) el.setAttribute(a, en);
      } else if (store && store[a] != null) {
        if (cur === toEn(store[a])) el.setAttribute(a, store[a]);
        delete store[a];
      }
    }
  }

  function walk(node) {
    if (node.nodeType === 3) return doText(node);
    if (node.nodeType === 1) {
      if (skipEl(node)) return;
      doAttrs(node);
      if (node.tagName === "TEMPLATE") walk(node.content);
    }
    const tw = document.createTreeWalker(node, NodeFilter.SHOW_ELEMENT | NodeFilter.SHOW_TEXT, {
      acceptNode: (n) => (n.nodeType === 1 && skipEl(n) ? NodeFilter.FILTER_REJECT : NodeFilter.FILTER_ACCEPT),
    });
    let n;
    while ((n = tw.nextNode())) {
      if (n.nodeType === 3) doText(n);
      else {
        doAttrs(n);
        if (n.tagName === "TEMPLATE") walk(n.content);
      }
    }
  }

  // Descripción para buscadores y redes
  const metas = [...document.querySelectorAll('meta[name="description"], meta[property="og:title"], meta[property="og:description"]')];
  function doMeta() {
    metas.forEach((m) => {
      if (!m.dataset.es) m.dataset.es = m.content;
      m.content = t(m.dataset.es);
    });
  }

  // Lo que main.js agregue o cambie después también se traduce
  new MutationObserver((list) => {
    for (const m of list) {
      if (m.type === "characterData") doText(m.target);
      else if (m.type === "attributes") doAttrs(m.target);
      else m.addedNodes.forEach(walk);
    }
  }).observe(root, { subtree: true, childList: true, characterData: true, attributes: true, attributeFilter: ATTRS });

  const buttons = [...document.querySelectorAll("[data-lang-toggle]")];
  function setLang(l, save) {
    lang = l === "en" ? "en" : "es";
    root.lang = lang;
    if (save) try { localStorage.setItem("lang", lang); } catch { /* sin almacenamiento */ }
    walk(root);
    doMeta();
    // La etiqueta se lee en el idioma al que se va a cambiar
    buttons.forEach((b) => b.setAttribute("aria-label", lang === "es" ? "Switch to English" : "Cambiar a español"));
    root.classList.remove("i18n-pending");
    document.dispatchEvent(new CustomEvent("langchange", { detail: lang }));
  }
  buttons.forEach((b) => b.addEventListener("click", () => setLang(lang === "es" ? "en" : "es", true)));

  window.I18N = { t, set: (l) => setLang(l, true), get lang() { return lang; } };

  // Idioma inicial: ?lang=en en la URL, la última elección o el idioma del navegador
  let saved = null;
  try { saved = localStorage.getItem("lang"); } catch { /* sin almacenamiento */ }
  const q = new URLSearchParams(location.search).get("lang");
  const nav = (navigator.language || "es").toLowerCase();
  setLang(q === "en" || q === "es" ? q : saved || (nav.startsWith("es") ? "es" : "en"), !!q);
})();
