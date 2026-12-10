### D.1 Development requests (25)

**Q01** (single) find the Q3 planning doc I saved in my drive last week  
*Abilities:* C1 search files in cloud storage  
*Narrative:* The user wants the agent to find a "Q3 planning doc" saved last week. “My drive” most likely means Google Drive (“My Drive” is its root folder). Relevant: tools that search or list files in Google Drive, ideally by name or modified date. Not relevant: tools for other storage (local disk, other doc apps), and tools that run commands or write/delete data.  
*Needed (2):* Google Drive: `search` ("Search for files in Google Drive") [C1]  
*Partial (1):* Google Sheets: `list_spreadsheets` ("Lists spreadsheets in the configured Drive folder (Service Account)…") [C1]  
*Not relevant (0), ranked high by BM25:* AWS Athena: `list_saved_queries` ("List all saved (named) queries in Athena"); Google Calendar: `find_free_time` ("Find available time slots in the calendar")

**Q02** (single) what will the weather be in Boston tomorrow  
*Abilities:* C1 weather forecast  
*Narrative:* The user wants the agent to describe Boston's weather for tomorrow. Tools that return weather for a city and a date, or that give the date needed to work out "tomorrow", are relevant; any other tools are not.  
*Needed (2):* mcp_weather: `get_weather_by_datetime_range` ("Retrieves weather information for a specified city between start and…") [C1]  
*Partial (1):* mcp_weather: `get_weather` ("Retrieves the current weather information for a given city.") [C1]  
*Not relevant (0), ranked high by BM25:* Tinybird: `llms-tinybird-docs` ("Contains the whole Tinybird product documentation, so you can use it…"); Momento: `set` ("Sets the value in cache with a given Time To Live (TTL) seconds. If a…")

**Q03** (single) show me which tables exist in our postgres database  
*Abilities:* C1 list database tables  
*Narrative:* The user wants the agent to return a full list of table names in their Postgres database. Tools that can get table names from a Postgres database are relevant; tools for other databases, or tools that return something other than table names, are not.  
*Needed (2):* PostgreSQL: `query` ("Execute read-only SQL queries against the connected database") [C1]  
*Partial (1):* Azure: `List and query databases` ("Lists and queries databases within an Azure Database for PostgreSQL -…") [C1]  
*Not relevant (0), ranked high by BM25:* Azure: `List tables in a Kusto database` ("Lists tables within a Kusto database."); ClickHouse: `list_tables` ("List all tables in a database.")

**Q04** (single) search the web for recent news about MCP security problems  
*Abilities:* C1 web search  
*Narrative:* The user wants the agent to find recent news about MCP security problems. Tools that search the web or news for this topic, ideally by date, are relevant. Tools that search other topics, or that look at the user's own systems or code instead of the web, are not.  
*Needed (2):* Exa: `web_search_exa` ("Performs real-time web searches with optimized results and content…") [C1]  
*Partial (1):* Financial Datasets: `get_company_news` ("Get news for a company.") [C1]  
*Not relevant (0), ranked high by BM25:* Dynatrace: `get_security_problems` ("Lists and retrieves security problems or vulnerability details."); Semgrep: `security_check` ("Scan code for security vulnerabilities")

**Q05** (single) find recent research papers about dense retrieval  
*Abilities:* C1 search academic papers  
*Narrative:* The user wants the agent to find recent research papers on dense retrieval. Tools that search or filter research papers are relevant; tools that search news, general articles, or other topics are not.  
*Needed (2):* Exa: `research_paper_search` ("Specialized search focused on academic papers and research content.") [C1]  
*Partial (1):* Firecrawl: `firecrawl_deep_research` ("Conduct deep web research on a query using intelligent crawling,…") [C1]  
*Not relevant (0), ranked high by BM25:* Basic Memory: `recent_activity` ("Find recently updated information."); Exa: `company_research` ("Comprehensive company research tool that crawls company websites to…")

**Q06** (multi) file a bug for this crash and notify the team on slack  
*Abilities:* C1 create issue/ticket; C2 send chat message  
*Narrative:* The user wants the agent to file a bug for the crash in an issue tracker such as GitHub or Jira (Slack can't create issues), and then notify the team on Slack. Relevant: tools that create an issue or ticket (C1) and tools that send a message on Slack (C2). Tools for other chat apps, or tools that do neither of these actions, are not relevant.  
*Needed (2):* Gitee: `create_issue` ("Create an issue") [C1]; Slack: `slack_post_message` ("Post a new message to a Slack channel") [C2]  
*Partial (1):* Dynatrace: `send_slack_message` ("Sends Slack messages using the Slack Connector.") [C2]  
*Not relevant (0), ranked high by BM25:* Rememberizer AI: `list_personal_team_knowledge_documents` ("Retrieves a paginated list of all documents in the personal/team…"); Graphlit: `Slack` ("Connects to Slack to ingest messages and files.")

**Q07** (multi) pull last month's sales numbers from our database and put them in a spreadsheet  
*Abilities:* C1 run SQL query; C2 write spreadsheet rows  
*Narrative:* The user wants last month's sales data copied from a company database into a spreadsheet, so the agent needs both a tool that runs a read query on a SQL database and a tool that writes rows into a spreadsheet. Tools that only create or share a spreadsheet help with setup but don't move the data. Tools for unrelated "monthly" data are not relevant.  
*Needed (2):* ClickHouse: `run_select_query` ("Execute SQL queries on your ClickHouse cluster.") [C1]; Google Sheets: `add_rows` ("Appends rows to the end of a sheet (after the last row with data).") [C2]  
*Partial (1):* Couchbase: `run_sqlpp_query` ("Run a SQL++ query on a specified scope. The `READ_ONLY_QUERY_MODE`…") [C1]  
*Not relevant (0), ranked high by BM25:* Chess.com: `get_player_games_by_month` ("Get a player's games for a specific month from Chess.com"); Okta: `get_user_last_location` ("Retrieves the last known location and login information for a user…")

**Q08** (multi) read the latest emails from my manager and add any meetings to my calendar  
*Abilities:* C1 read email; C2 create calendar event  
*Narrative:* The user wants the agent to find recent emails from one sender (their manager), pick out meeting invitations, and add them to a calendar. Relevant: tools that search or read email, ideally filtered by sender, and tools that create calendar events. Tools that only show free time or read web pages are not enough.  
*Needed (2):* Apple Calendar: `Event Creation` ("Creates calendar events based on natural language input.") [C2]; Gmail: `search_emails` ("Searches for emails using Gmail search syntax.") [C1]  
*Partial (1):* Apple Calendar: `Smart Schedule Management & Availability` ("Provides information about the user's schedule and finds available…") [C2]  
*Not relevant (0), ranked high by BM25:* Talk To Figma: `read_my_design` ("Get detailed node information about the current selection without…"); Alibaba Cloud AnalyticDB for MySQL: `execute_sql` ("Execute a SQL query in the AnalyticDB for MySQL Cluster")

**Q09** (multi) take a screenshot of our homepage and post it in the team chat  
*Abilities:* C1 browser screenshot; C2 send chat message (with file)  
*Narrative:* The user wants a screenshot of the company's website and wants it posted to the team's chat. Relevant: tools that capture a screenshot of a web page by URL, and tools that post a message to a team channel. The query doesn't name the chat app, so any team chat counts, but personal or social messaging does not.  
*Needed (2):* Hyperbrowser: `scrape_webpage` ("Extract formatted (markdown, screenshot etc) content from any webpage") [C1]; Discord: `send-message` ("Sends a message to a specified Discord channel.") [C2]  
*Partial (1):* Graphlit: `Screenshot Page` ("Takes screenshots of web pages and ingests them.") [C1]  
*Not relevant (0), ranked high by BM25:* HDW LinkedIn: `send_linkedin_chat_message` ("Send a chat message using the LinkedIn management API."); HDW LinkedIn: `get_linkedin_post_reposts` ("Retrieve reposts for a LinkedIn post.")

**Q10** (vague) help me remember what we decided about pricing  
*Abilities:* C1 search notes / knowledge base / memory  
*Narrative:* The user wants to recall a past team decision about pricing, so the agent has to search wherever the team's notes or memory live. The query names no product, so any tool that searches a personal or team knowledge base is relevant. Tools that save new notes, return price data, or search public sources are not.  
*Needed (2):* Graphlit: `Query Contents` ("Searches and retrieves contents from the knowledge base.") [C1]  
*Partial (1):* Box: `box_hubs_ask_ai_tool` ("Ask Box AI about a hub. There is currently no way via API to discover…") [C1]  
*Not relevant (0), ranked high by BM25:* Tinybird: `llms-tinybird-docs` ("Contains the whole Tinybird product documentation, so you can use it…"); NS Travel Information: `Ticket Prices` ("Gets accurate pricing for single and return journeys, including…")

**Q11** (single) translate this paragraph into Japanese  
*Abilities:* C1 translate text.  
*Narrative:* The user wants the agent to translate a given paragraph into Japanese. Relevant: tools that translate text between languages. Tools that only manage translation memories or glossaries help at most a little. Tools for other languages-as-in-programming (code, LSP) are not relevant.  
*Needed (2):* Lara Translate: `translate` ("Translate text between languages") [C1]  
*Not relevant (0), ranked high by BM25:* Lara Translate: `import_tmx` ("Import a TMX file into a memory"); Pinecone: `process-document` ("Process a document into chunks and upsert them into the Pinecone…")

**Q12** (single) how much did we spend on AWS last month  
*Abilities:* C1 get cloud cost / billing data.  
*Narrative:* The user wants last month's AWS bill. Relevant: tools that return AWS cost or spending data, ideally by time range. Tools that report costs of other services, or that list AWS resources without cost, are not relevant.  
*Needed (2):* AWS: `Analyze and Visualize Costs` ("Analyze and visualize AWS costs.") [C1]  
*Partial (1):* AWS Athena: `run_query` ("Execute a SQL query using AWS Athena") [C1]  
*Not relevant (0), ranked high by BM25:* Ramp: `load_spend_limits` ("Loads spend limits data."); Ramp: `load_spend_programs` ("Loads spend programs data.")

**Q13** (single) get driving directions from Boston to New York  
*Abilities:* C1 road directions / route between two places.  
*Narrative:* The user wants a driving route between two cities. Relevant: tools that compute directions or routes between locations. Train-journey planners are a partial substitute (wrong mode). Routes in other senses (API gateway routes, token swap routes, Strava running routes) are not relevant.  
*Needed (2):* AWS: `Calculate Routes Between Locations` ("Calculate routes between locations with turn-by-turn directions.") [C1]  
*Partial (1):* NS Travel Information: `Journey Planning` ("Finds optimal travel routes with transfers and real-time updates.") [C1]  
*Not relevant (0), ranked high by BM25:* Anki: `get_new_cards` ("Returns n number of cards from new"); Aranet4: `fetch_new_data` ("Fetch new data from the configured nearby Aranet4 device and save it…")

**Q14** (single) which of our kubernetes pods are crashing  
*Abilities:* C1 list pods with their status (or events/logs that show crashes).  
*Narrative:* The user wants to know which Kubernetes pods are failing. Relevant: tools that list pods or their status in a cluster; pod logs are a partial substitute (they explain a crash but don't find which pod). Tools that delete or run pods, or that watch other systems, are not relevant.  
*Needed (2):* Kubernetes and OpenShift: `pods_list` ("List all the Kubernetes pods in the current cluster from all…") [C1]  
*Partial (1):* Dynatrace: `list_problems` ("Lists problem details from your services, such as Kubernetes.") [C1]  
*Not relevant (0), ranked high by BM25:* Kubernetes and OpenShift: `pods_delete` ("Delete a Kubernetes Pod in the current or provided namespace with the…"); Kubernetes and OpenShift: `pods_run` ("Run a Kubernetes Pod in the current or provided namespace with the…")

**Q15** (single) convert this pdf into markdown  
*Abilities:* C1 convert a PDF to markdown/text.  
*Narrative:* The user wants a PDF turned into markdown. Relevant: tools that convert or extract PDF content to markdown or text. Converters for other formats (web pages, docx, audio) are a partial substitute at most if they can't read PDFs.  
*Needed (2):* Vectorize: `extract` ("Extracts text from a document and chunks it into Markdown format.") [C1]  
*Partial (1):* Exa: `crawling` ("Extracts content from specific URLs, useful for reading articles,…") [C1]  
*Not relevant (0), ranked high by BM25:* AWS: `Convert Documentation to Markdown` ("Convert AWS documentation to markdown format."); Markdownify: `webpage-to-markdown` ("Convert web pages to Markdown")

**Q16** (multi) check why the CI build failed on our repo and open a pull request with the fix  
*Abilities:* C1 get CI build status/logs, C2 create a pull/merge request.  
*Narrative:* The user wants the agent to inspect a failed CI run and then open a PR. Relevant: tools that read CI build/workflow status or logs (GitHub Actions, CircleCI, Bitrise...) (C1), and tools that create a pull or merge request (C2). Tools that only list branches or review PRs are partial at most.  
*Needed (2):* Bitrise: `get_build` ("Get a specific build of a given app") [C1]; Gitee: `create_pull` ("Create a pull request") [C2]  
*Partial (1):* Bitrise: `list_pipelines` ("List all pipelines and standalone builds of an app") [C1]  
*Not relevant (0), ranked high by BM25:* GitHub: `get_pull_request_reviews` ("Get the reviews on a pull request"); GitHub: `get_pull_request_comments` ("Get the review comments on a pull request")

**Q17** (multi) find a free slot on my calendar next week and email the client an invite  
*Abilities:* C1 find free time in a calendar, C2 send an email.  
*Narrative:* The user wants the agent to find open time and email a client. Relevant: tools that find free/available time slots (C1) and tools that send email (C2). Creating a calendar event is a partial substitute for C2 (an invite, but not an email); drafting an email without sending is partial.  
*Needed (2):* Apple Calendar: `Smart Schedule Management & Availability` ("Provides information about the user's schedule and finds available…") [C1]; Gmail: `send_email` ("Sends a new email immediately.") [C2]  
*Partial (1):* Apple Calendar: `Event Creation` ("Creates calendar events based on natural language input.") [C2]  
*Not relevant (0), ranked high by BM25:* Ghost: `Delete Invite` ("Remove an invite."); Google Calendar: `update_event` ("Update an existing calendar event")

**Q18** (multi) look up the current bitcoin price and post it to our discord channel  
*Abilities:* C1 get a current crypto price, C2 send a Discord message.  
*Narrative:* The user wants the live BTC price posted to Discord. Relevant: tools that return a current cryptocurrency price (C1) and tools that post a message to a Discord channel (C2). Historical prices, price predictions, and other chat apps are partial or not relevant.  
*Needed (2):* Financial Datasets: `get_current_crypto_price` ("Get the current / latest price of a crypto currency.") [C1]; Discord: `send-message` ("Sends a message to a specified Discord channel.") [C2]  
*Partial (1):* Financial Datasets: `get_crypto_prices` ("Gets historical prices for a crypto currency.") [C1]  
*Not relevant (0), ranked high by BM25:* Slack: `slack_post_message` ("Post a new message to a Slack channel"); Discord: `delete_channel` ("Delete a channel")

**Q19** (multi) save the content of this web page into my obsidian notes  
*Abilities:* C1 fetch a web page's content, C2 create a note in Obsidian.  
*Narrative:* The user wants a web page captured into an Obsidian vault. Relevant: tools that fetch or scrape a page's content by URL (C1) and tools that create or edit an Obsidian note (C2). Other note apps are a partial substitute for C2; web *search* tools are not C1.  
*Needed (2):* Exa: `crawling` ("Extracts content from specific URLs, useful for reading articles,…") [C1]; obsidian-mcp: `create-note` ("Create a new note") [C2]  
*Partial (1):* AgentQL: `extract-web-data` ("Extracts structured data from a given URL using a prompt to describe…") [C1]  
*Not relevant (0), ranked high by BM25:* Membase: `save_message` ("Save a message/memory into the current conversation."); obsidian-mcp: `search-vault` ("Search notes in the vault")

**Q20** (multi) create a stripe invoice for this customer and add a follow-up task to my todo list  
*Abilities:* C1 create an invoice, C2 create a task.  
*Narrative:* The user wants a Stripe invoice and a reminder task. Relevant: tools that create a Stripe invoice (C1; other billing systems like Xero are partial) and tools that create a task in a to-do app (C2). Listing invoices or tasks is partial at most.  
*Needed (2):* Dart: `create_task` ("Create a new task with title, description, status, priority, size,…") [C2]; Stripe: `createInvoice` ("Creates a new invoice in Stripe.") [C1]  
*Partial (1):* Stripe: `listCustomers` ("Lists all customers in Stripe.") [C1]  
*Not relevant (0), ranked high by BM25:* ClickUp: `create_task_comment` ("Add a comment to a task"); Stripe: `customer_create` ("Create a new customer")

**Q21** (multi) find new errors in sentry and open a linear ticket for each one  
*Abilities:* C1 read error reports from an error tracker, C2 create a Linear issue.  
*Narrative:* The user wants the agent to triage new Sentry errors into Linear. Relevant: tools that read issues/errors from Sentry (C1; other error trackers like Raygun are partial) and tools that create a Linear issue (C2; other issue trackers are partial).  
*Needed (2):* Linear: `linear_create_issue` ("Create a new Linear issue.") [C2]; Sentry: `get_sentry_issue` ("Retrieve and analyze a Sentry issue by ID or URL") [C1]  
*Partial (1):* Gitee: `create_issue` ("Create an issue") [C2]  
*Not relevant (0), ranked high by BM25:* lsp-mcp: `get_diagnostics` ("Gets diagnostic messages (errors, warnings) for one or all open files."); Airflow: `Get Import Errors` ("Lists all import errors.")

**Q22** (vague) something is wrong with our website, it's really slow  
*Abilities:* C1 look at monitoring data (metrics, traces, logs, problems) for a web service.  
*Narrative:* The user doesn't name a tool; the agent needs observability data to find why the site is slow. Relevant: tools that query performance metrics, traces, logs, or detected problems of a running service (Datadog, Grafana, Dynatrace, Raygun, Logfire...). Tools that test or build code, or check other kinds of "speed", are not relevant.  
*Needed (2):* Dynatrace: `list_problems` ("Lists problem details from your services, such as Kubernetes.") [C1]  
*Partial (1):* Azure: `Query logs using KQL` ("Queries logs using KQL.") [C1]  
*Not relevant (0), ranked high by BM25:* ScreenshotOne: `render-website-screenshot` ("Render a screenshot of a website and returns it as an image."); Momento: `set` ("Sets the value in cache with a given Time To Live (TTL) seconds. If a…")

**Q23** (vague) help me get ready for my trip to Tokyo  
*Abilities:* C1 find a place to stay or plan the trip, C2 check the weather at the destination.  
*Narrative:* Underspecified trip help. Relevant: tools that search lodging or travel plans/places (C1) and tools that return a weather forecast for a city and dates (C2). Travel tools tied to another country (Dutch trains) and generic web search are partial at most.  
*Needed (2):* Airbnb: `airbnb_search` ("Search for Airbnb listings") [C1]; mcp_weather: `get_weather_by_datetime_range` ("Retrieves weather information for a specified city between start and…") [C2]  
*Partial (1):* AWS: `Get Details for Specific Places` ("Get details for specific places by PlaceId.") [C1]  
*Not relevant (0), ranked high by BM25:* Telegram: `get_me` ("Get your user info."); Logfire: `get_logfire_records_schema` ("Get the OpenTelemetry schema to help with custom queries")

**Q24** (vague) how are our finances looking this month  
*Abilities:* C1 read accounting / financial reports or transactions for the business.  
*Narrative:* The user wants an overview of the company's finances. Relevant: tools that return the business's own financial reports, balances, or transactions (Xero profit-and-loss, Ramp transactions, Stripe balance). Public-company financial data (stock statements of other companies) and crypto prices are not relevant.  
*Needed (2):* Ramp: `load_transactions` ("Loads transactions data.") [C1]  
*Partial (1):* Stripe: `retrieveBalance` ("Retrieves the current balance in Stripe.") [C1]  
*Not relevant (0), ranked high by BM25:* Chess.com: `get_player_games_by_month` ("Get a player's games for a specific month from Chess.com"); Octagon: `octagon-investors-agent` ("A specialized database agent for looking up information on investors.")

**Q25** (vague) I need a picture for my blog post  
*Abilities:* C1 generate or find an image.  
*Narrative:* The user wants an image for a post; the agent can generate one or find one. Relevant: tools that generate images from text, or search/fetch suitable images. Tools that publish blog posts, or screenshot pages, are not relevant.  
*Needed (2):* AWS: `Text-Based Image Generation` ("Generate images using text with customizable parameters.") [C1]  
*Partial (1):* Graphlit: `Publish as Image (OpenAI Image Generation)` ("Publishes content as an image using OpenAI.") [C1]  
*Not relevant (0), ranked high by BM25:* DevHub: `update_blog_post` ("Updates an existing blog post's title and/or content."); DevHub: `get_blog_post` ("Retrieves a single blog post by ID, including its title, date, and…")

### D.2 Held-out requests (50)

**H01** (0 abilities) Post a tweet on X announcing our v2.0 release and include the changelog link.  
*Abilities:* none (NO-TOOL CHECK)  
*Narrative:* Needs posting to X/Twitter; no listed server publishes to X. Slack, Discord, Telegram and web scrapers are not relevant, so nothing in the catalogue fits.  
*Needed (2):* none (no tool in the catalogue can serve it)  
*Partial (1):* Graphlit: `Twitter/X` ("Sends notifications to Twitter/X.")  
*Not relevant (0), ranked high by BM25:* DevHub: `create_blog_post` ("Creates a new blog post. The content should be in HTML format and…"); Graphlit: `Twitter/X` ("Connects to Twitter/X to ingest tweets and media.")

**H02** (0 abilities) Can you order me a large pepperoni pizza from Domino's to be delivered at 7pm tonight?  
*Abilities:* none (NO-TOOL CHECK)  
*Narrative:* Needs food ordering and delivery; no server does this. Fewsats purchasing, maps and place search are at most loosely related and cannot place the order.  
*Needed (2):* none (no tool in the catalogue can serve it)  
*Not relevant (0), ranked high by BM25:* Everything: `annotatedMessage` ("Demonstrates how annotations can be used to provide metadata about…"); Terminal-Control: `delete_file_content` ("Delete content at specific row(s) from a file.")

**H03** (0 abilities) I need to get across the city tomorrow morning and don't want to drive, can you get someone to pick me up?  
*Abilities:* none (NO-TOOL CHECK)  
*Narrative:* Needs ride hailing; no listed server can book a ride. Maps and route tools only compute travel time and are not a booking tool.  
*Needed (2):* none (no tool in the catalogue can serve it)  
*Not relevant (0), ranked high by BM25:* Graphlit: `Google Drive` ("Connects to Google Drive to ingest files."); Graphlit: `OneDrive` ("Connects to OneDrive to ingest files.")

**H04** (0 abilities) Create a new page in my Notion workspace called Q1 Roadmap and add a checklist of milestones.  
*Abilities:* none (NO-TOOL CHECK)  
*Narrative:* Needs Notion; no Notion server exists. Outline, Obsidian, Airtable and similar are different products and not relevant.  
*Needed (2):* none (no tool in the catalogue can serve it)  
*Partial (1):* Atlassian: `confluence_create_page` ("Create a new page")  
*Not relevant (0), ranked high by BM25:* Bitrise: `create_workspace_group` ("Create a group in a workspace"); SingleStore: `create_virtual_workspace` ("Create a new starter workspace with a user")

**H05** (0 abilities) Play my Discover Weekly playlist on Spotify and turn the volume down a bit.  
*Abilities:* none (NO-TOOL CHECK)  
*Narrative:* Needs Spotify playback control; none of the servers control music apps. Siri Shortcuts or Reaper are not relevant.  
*Needed (2):* none (no tool in the catalogue can serve it)  
*Not relevant (0), ranked high by BM25:* Docker: `remove_volume` ("Removes a Docker volume."); Docker: `create_volume` ("Creates a new Docker volume.")

**H06** (0 abilities) I need to sort out my taxes for this year, can you file them for me?  
*Abilities:* none (NO-TOOL CHECK)  
*Narrative:* Needs filing a tax return with a tax authority; no server does it. Accounting tools like Xero are not tax filing.  
*Needed (2):* none (no tool in the catalogue can serve it)  
*Not relevant (0), ranked high by BM25:* YouTube: `videos.searchVideos` ("Search for videos across YouTube."); Alibaba Cloud AnalyticDB for MySQL: `execute_sql` ("Execute a SQL query in the AnalyticDB for MySQL Cluster")

**H07** (0 abilities) Book a round-trip flight from Boston to Hong Kong leaving December 20 and returning January 5, cheapest economy fare.  
*Abilities:* none (NO-TOOL CHECK)  
*Narrative:* Needs airline search and booking; no server offers flights. Train info, Airbnb and Google Maps do not cover flights.  
*Needed (2):* none (no tool in the catalogue can serve it)  
*Partial (1):* Google Custom Search: `search` ("Perform web searches using Google Custom Search API.")  
*Not relevant (0), ranked high by BM25:* Hyperliquid: `get_l2_book` ("Access the L2 order book for any token"); Kong Konnect: `Query API Requests` ("Query and analyze Kong API Gateway requests with customizable filters.")

**H08** (0 abilities) Reply to the WhatsApp message from my mum and tell her I'll be home late tonight.  
*Abilities:* none (NO-TOOL CHECK)  
*Narrative:* Needs WhatsApp messaging; no WhatsApp server. Telegram, iMessage, Discord and Slack servers are other products and not relevant.  
*Needed (2):* none (no tool in the catalogue can serve it)  
*Partial (1):* mac-messages-mcp: `send_message` ("Sends a new message through iMessage.")  
*Not relevant (0), ranked high by BM25:* Slack: `slack_reply_to_thread` ("Reply to a specific message thread"); iTerm MCP: `read_terminal_output` ("Reads the requested number of lines from the active iTerm terminal.")

**H09** (0 abilities) Our website feels really slow for visitors in Asia, can you flush the CDN cache and fix it?  
*Abilities:* none (NO-TOOL CHECK)  
*Narrative:* Needs CDN or edge-cache administration such as Cloudflare; none of the servers manage a CDN. Monitoring and hosting tools are only loosely related.  
*Needed (2):* none (no tool in the catalogue can serve it)  
*Not relevant (0), ranked high by BM25:* ScreenshotOne: `render-website-screenshot` ("Render a screenshot of a website and returns it as an image."); Tinybird: `llms-tinybird-docs` ("Contains the whole Tinybird product documentation, so you can use it…")

**H10** (0 abilities) Trigger the Jenkins nightly-build job for the payments service and tell me when it finishes green.  
*Abilities:* none (NO-TOOL CHECK)  
*Narrative:* Needs Jenkins; only CircleCI, GitHub Actions and Bitrise exist, which are different CI products and not relevant to a Jenkins job.  
*Needed (2):* none (no tool in the catalogue can serve it)  
*Partial (1):* Bitrise: `trigger_bitrise_build` ("Trigger a new build/pipeline for a specified Bitrise app")  
*Not relevant (0), ranked high by BM25:* Xero-mcp-server: `list_payments` ("Retrieves payments for invoices and credit notes"); lsp-mcp: `close_document` ("Closes a file in the LSP server when you're done working with it.")

**H11** (1 abilities) Use Open-Meteo to get the three-day forecast for Hong Kong.  
*Abilities:* C1 get weather forecast  
*Narrative:* Weather forecast lookup is the single need; mcp_weather is the relevant tool. Web search tools are only partially relevant.  
*Needed (2):* mcp_weather: `get_weather_by_datetime_range` ("Retrieves weather information for a specified city between start and…") [C1]  
*Partial (1):* mcp_weather: `get_weather` ("Retrieves the current weather information for a given city.")  
*Not relevant (0), ranked high by BM25:* AWS Cost Explorer: `get_ec2_spend_last_day` ("Retrieves EC2 spending data for the previous day"); gotoHuman: `get-form-schema` ("Get the schema to use when requesting a human review for a given form.")

**H12** (1 abilities) What time is it in Hong Kong when it's 3pm Friday in New York? I need to tell my manager.  
*Abilities:* C1 convert time between timezones  
*Narrative:* Timezone conversion; the Time server is relevant. Calendar tools are not needed.  
*Needed (2):* Time: `convert_time` ("Convert time between timezones.") [C1]  
*Partial (1):* Travel Planner: `getTimeZone` ("Get timezone information for a location")  
*Not relevant (0), ranked high by BM25:* Tinybird: `llms-tinybird-docs` ("Contains the whole Tinybird product documentation, so you can use it…"); lsp-mcp: `close_document` ("Closes a file in the LSP server when you're done working with it.")

**H13** (1 abilities) Our nightly data jobs keep failing and I can't tell which ones broke or since when.  
*Abilities:* C1 check status of scheduled data jobs/pipelines  
*Narrative:* Needs job or DAG run status; Airflow and Databricks job tools are relevant. Observability servers are only partially relevant.  
*Needed (2):* Keboola: `get_job_detail` ("Retrieves detailed information about a specific job, identified by…") [C1]  
*Partial (1):* Dynatrace: `list_problems` ("Lists problem details from your services, such as Kubernetes.")  
*Not relevant (0), ranked high by BM25:* Heurist Mesh Agent: `get_token_info` ("Get detailed token information and market data using CoinGecko ID…"); Thirdweb: `get_tools` ("Retrieves a list of tools for AI agents, which can be used with…")

**H14** (1 abilities) Create a Linear issue titled 'Login page returns 500 on Safari' and put it in the Web team's backlog.  
*Abilities:* C1 create issue in Linear  
*Narrative:* Creating a Linear issue; both Linear servers are relevant. Jira, GitHub issues or ClickUp are different products and not relevant.  
*Needed (2):* Linear: `linear_create_issue` ("Create a new Linear issue.") [C1]  
*Partial (1):* Linear (Go): `linear_get_teams` ("Retrieves Linear teams with an optional name filter.")  
*Not relevant (0), ranked high by BM25:* Linear (Go): `linear_update_issue` ("Updates an existing Linear issue's properties."); Linear: `linear_update_issue` ("Update an existing Linear issue.")

**H15** (1 abilities) Add a reminder in Todoist to renew my passport before March.  
*Abilities:* C1 create a task/reminder  
*Narrative:* Create a task in a to-do app; Todoist is the named and best match, TickTick and Google Tasks are partially relevant alternatives. Calendar tools are weaker.  
*Needed (2):* Todoist: `todoist_create_task` ("Create new tasks with various attributes.") [C1]  
*Partial (1):* Dart: `create_task` ("Create a new task with title, description, status, priority, size,…")  
*Not relevant (0), ranked high by BM25:* ServiceNow: `add_comment` ("Add a comment to an incident in ServiceNow"); ServiceNow: `add_group_members` ("Add members to a group in ServiceNow")

**H16** (1 abilities) I'd like to know whether huge crypto transfers have been happening lately.  
*Abilities:* C1 track large crypto transactions  
*Narrative:* Needs large-transaction monitoring; whale-tracker-mcp is relevant. Crypto price and news servers are only partially relevant.  
*Needed (2):* whale-tracker-mcp: `get_recent_transactions` ("Fetch recent whale transactions with optional filters for blockchain,…") [C1]  
*Partial (1):* CoinMarketCap: `contentLatest` ("Get latest cryptocurrency news and content")  
*Not relevant (0), ranked high by BM25:* Virtual location (Google Street View,etc.): `tips` ("Guides you on how to set up features that have not yet been set."); Virtual location (Google Street View,etc.): `add_like` ("Adds a like to the specified post.")

**H17** (1 abilities) Search arXiv for recent papers on evaluating retrieval-augmented generation.  
*Abilities:* C1 search arXiv papers  
*Narrative:* Academic paper search on arXiv; Scholarly is relevant, DBLP is partially relevant. General web search is only partial.  
*Needed (2):* Scholarly: `search-arxiv` ("Search arXiv for articles related to the given keyword.") [C1]  
*Partial (1):* Exa: `research_paper_search` ("Specialized search focused on academic papers and research content.")  
*Not relevant (0), ranked high by BM25:* Memory: `search_nodes` ("Search for nodes based on a query."); AWS: `Code Scanning for Secure Diagram Generation` ("Scan code to ensure secure diagram generation.")

**H18** (1 abilities) Turn quarterly sales of 12, 18, 15 and 22 into a bar chart image I can drop into my slides.  
*Abilities:* C1 generate a bar chart image  
*Narrative:* Chart generation from given numbers; QuickChart and Vega-Lite are relevant. Spreadsheet or SQL servers are not needed.  
*Needed (2):* QuickChart: `generate_chart` ("Generate a chart URL using QuickChart.io") [C1]  
*Partial (1):* StarRocks: `query_and_plotly_chart` ("Executes a SQL query, loads the results into a Pandas DataFrame, and…")  
*Not relevant (0), ranked high by BM25:* Pinecone: `process-document` ("Process a document into chunks and upsert them into the Pinecone…"); Solana Agent Kit: `depositIntoDriftVault` ("Deposits tokens into a Drift vault.")

**H19** (1 abilities) I'm driving to a big US national park this weekend, is anything closed or dangerous there?  
*Abilities:* C1 get national park alerts  
*Narrative:* Park alerts and closures; National Parks is relevant. Weather is only partially relevant, general web search is a weaker fallback.  
*Needed (2):* National Parks: `getAlerts` ("Get current alerts for national parks including closures, hazards,…") [C1]  
*Partial (1):* National Parks: `findParks` ("Search for national parks based on various criteria")  
*Not relevant (0), ranked high by BM25:* Box: `box_hubs_ask_ai_tool` ("Ask Box AI about a hub. There is currently no way via API to discover…"); iTerm MCP: `send_control_character` ("Sends a control character to the active iTerm terminal.")

**H20** (1 abilities) List the Docker containers currently running on my machine.  
*Abilities:* C1 list running Docker containers  
*Narrative:* Listing containers; Docker is relevant. Kubernetes servers and the terminal tools are only partially relevant.  
*Needed (2):* Docker: `list_containers` ("Lists all existing containers.") [C1]  
*Partial (1):* JDBC: `containers` ("A server for working with Docker/Podman/OCI compatible container…")  
*Not relevant (0), ranked high by BM25:* consul-mcp: `List running services` ("Lists all currently running services."); ClickUp: `get_current_time_entry` ("Get currently running timer")

**H21** (2 abilities) Get the failure logs for the latest failed CircleCI pipeline on my backend repo and file a Linear issue summarizing the error.  
*Abilities:* C1 get failure logs of latest CircleCI pipeline; C2 create Linear issue  
*Narrative:* Read CI failure logs, then create a ticket. CircleCI for C1, Linear for C2. GitHub Actions is the wrong CI product; Jira is the wrong tracker.  
*Needed (2):* CircleCI: `get_build_failure_logs` ("Retrieves detailed failure logs from CircleCI builds. Can be used…") [C1]; Linear: `linear_create_issue` ("Create a new Linear issue.") [C2]  
*Partial (1):* CircleCI: `get_latest_pipeline_status` ("Retrieves the status of the latest pipeline for a given branch. Can…")  
*Not relevant (0), ranked high by BM25:* CircleCI: `config_helper` ("Assists with CircleCI configuration tasks by providing guidance and…"); Codacy: `codacy_get_file_issues` ("Get the issue list for a file in a repository.")

**H22** (2 abilities) Find a free slot tomorrow afternoon on my Google Calendar and set up a 30-minute catch-up with Sam.  
*Abilities:* C1 find free time slots on calendar; C2 create calendar event  
*Narrative:* Free-slot search then event creation, both in Google Calendar. Apple Calendar is a different product and only partially relevant.  
*Needed (2):* Google Calendar: `create_event` ("Create a new calendar event") [C2]; Google Calendar: `find_free_time` ("Find available time slots in the calendar") [C1]  
*Partial (1):* Apple Calendar: `Event Creation` ("Creates calendar events based on natural language input.")  
*Not relevant (0), ranked high by BM25:* Virtual location (Google Street View,etc.): `tips` ("Guides you on how to set up features that have not yet been set."); Google Calendar: `delete_event` ("Delete a calendar event")

**H23** (2 abilities) Customers say checkout keeps breaking; find out what errors are happening and let the team know in chat.  
*Abilities:* C1 find recent application errors; C2 post message to team chat  
*Narrative:* Error reports from Sentry or Raygun for C1; a chat posting server such as Discord for C2. Reading-only chat tools or metrics servers are only partially relevant.  
*Needed (2):* Dynatrace: `send_slack_message` ("Sends Slack messages using the Slack Connector.") [C2]; Logfire: `find_exceptions` ("Get exception counts from traces grouped by file") [C1]  
*Partial (1):* Azure: `Query logs using KQL` ("Queries logs using KQL.")  
*Not relevant (0), ranked high by BM25:* Stripe: `listCustomers` ("Lists all customers in Stripe."); Telegram: `get_direct_chat_by_contact` ("Find direct chat with a contact.")

**H24** (2 abilities) Scrape the pricing page at example.com/pricing with Firecrawl and save the plans as new rows in my Airtable base.  
*Abilities:* C1 scrape a web page; C2 add records to Airtable  
*Narrative:* Scrape then write to Airtable. Firecrawl for C1 (other scrapers partially), Airtable write tools for C2. Google Sheets is a different product.  
*Needed (2):* Firecrawl: `firecrawl_scrape` ("Scrape content from a single URL with advanced options.") [C1]; Airtable: `create_record` ("Creates a new record in a table") [C2]  
*Partial (1):* Firecrawl: `firecrawl_search` ("Search the web and optionally extract content from search results.")  
*Not relevant (0), ranked high by BM25:* NS Travel Information: `Ticket Prices` ("Gets accurate pricing for single and return journeys, including…"); Airtable: `create_table` ("Creates a new table in a base")

**H25** (2 abilities) Grab Apple's revenue for the last four years and draw a line chart of it.  
*Abilities:* C1 get annual revenue from financial statements; C2 draw a line chart  
*Narrative:* Income statement data for C1 from Financial Datasets, Octagon or EDGAR; chart tool for C2 (Vega-Lite or QuickChart). Crypto price servers are not relevant.  
*Needed (2):* Financial Datasets: `get_income_statements` ("Get income statements for a company.") [C1]; QuickChart: `generate_chart` ("Generate a chart URL using QuickChart.io") [C2]  
*Partial (1):* StarRocks: `query_and_plotly_chart` ("Executes a SQL query, loads the results into a Pandas DataFrame, and…")  
*Not relevant (0), ranked high by BM25:* Apple Calendar: `Smart Schedule Management & Availability` ("Provides information about the user's schedule and finds available…"); Okta: `get_user_last_location` ("Retrieves the last known location and login information for a user…")

**H26** (2 abilities) I want to remember the main points of this online article so I stop forgetting them.  
*Abilities:* C1 fetch article text; C2 create flashcards  
*Narrative:* Get the article content, then make spaced-repetition cards with Rember or Anki. Note-taking servers are only partially relevant for C2.  
*Needed (2):* Exa: `crawling` ("Extracts content from specific URLs, useful for reading articles,…") [C1]; Rember: `create_flashcards` ("Creates flashcards with AI by taking a list of notes from Claude and…") [C2]  
*Partial (1):* Kagi Search: `summarizer` ("Generates a summary of the content, such as a video, based on the URL…")  
*Not relevant (0), ranked high by BM25:* iTerm MCP: `send_control_character` ("Sends a control character to the active iTerm terminal."); iTerm MCP: `write_to_terminal` ("Writes to the active iTerm terminal, often used to run a command.…")

**H27** (2 abilities) Query our Neon Postgres database for users who signed up this week, then write the count into a Google Sheets tab called Weekly Signups.  
*Abilities:* C1 run SQL on Neon Postgres; C2 write result into Google Sheets  
*Narrative:* SQL query on Neon for C1; Google Sheets write for C2. Other databases or Airtable are different products.  
*Needed (2):* Neon: `run_sql` ("Executes a single SQL query against a specified Neon database.…") [C1]; Google Sheets: `update_cells` ("Writes data to a specific range. Overwrites existing data.") [C2]  
*Partial (1):* Heroku: `pg_psql` ("Execute SQL queries against the Heroku PostgreSQL database.")  
*Not relevant (0), ranked high by BM25:* Google Sheets: `renameSheet` ("Renames an existing sheet tab."); Google Sheets: `copySheet` ("Copies a sheet tab between spreadsheets (optionally renaming it).")

**H28** (2 abilities) Translate this release note into Japanese and email it to tokyo-team@acme.com.  
*Abilities:* C1 translate text to Japanese; C2 send email  
*Narrative:* Translation then email. Lara Translate for C1; Gmail tools for C2. Reading-only email functions are not enough.  
*Needed (2):* Lara Translate: `translate` ("Translate text between languages") [C1]; Gmail: `send_email` ("Sends a new email immediately.") [C2]  
*Partial (1):* Graphlit: `Email` ("Sends notifications via email.")  
*Not relevant (0), ranked high by BM25:* Pinecone: `process-document` ("Process a document into chunks and upsert them into the Pinecone…"); Vectorize: `extract` ("Extracts text from a document and chunks it into Markdown format.")

**H29** (2 abilities) Help me find the quickest way from Amsterdam Centraal to Utrecht tomorrow and tell me whether it will rain.  
*Abilities:* C1 plan train journey; C2 check weather  
*Narrative:* Train journey planning with NS; weather lookup with mcp_weather. Google Maps is only partially relevant for the rail route.  
*Needed (2):* NS Travel Information: `Journey Planning` ("Finds optimal travel routes with transfers and real-time updates.") [C1]; mcp_weather: `get_weather_by_datetime_range` ("Retrieves weather information for a specified city between start and…") [C2]  
*Partial (1):* AWS: `Calculate Routes Between Locations` ("Calculate routes between locations with turn-by-turn directions.")  
*Not relevant (0), ranked high by BM25:* Bitrise: `me` ("Get info from the currently authenticated user account"); Telegram: `get_me` ("Get your user info.")

**H30** (2 abilities) List my past-due Stripe subscriptions and send a Slack message to #finance with the customer names.  
*Abilities:* C1 list past-due Stripe subscriptions; C2 post Slack message  
*Narrative:* Stripe subscription listing for C1; Slack posting for C2. Xero invoices are a different product; Discord or Telegram are other chat apps.  
*Needed (2):* Stripe: `listSubscriptions` ("Lists all subscriptions in Stripe.") [C1]; Slack: `slack_post_message` ("Post a new message to a Slack channel") [C2]  
*Partial (1):* Dynatrace: `send_slack_message` ("Sends Slack messages using the Slack Connector.")  
*Not relevant (0), ranked high by BM25:* Discord: `send_message` ("Send a message to a specific channel"); Telegram: `send_message` ("Send a message to a specific chat.")

**H31** (3 abilities) Find pods crashing in the production namespace, grab their logs, and create a Jira ticket with what you find.  
*Abilities:* C1 list crashing pods; C2 get pod logs; C3 create Jira ticket  
*Narrative:* Kubernetes server tools for C1 and C2; Atlassian Jira for C3. Linear or GitHub issues are different trackers.  
*Needed (2):* Atlassian: `jira_create_issue` ("Create a new issue") [C3]; Kubernetes and OpenShift: `pods_list` ("List all the Kubernetes pods in the current cluster from all…") [C1]; Kubernetes and OpenShift: `pods_log` ("Get the logs of a Kubernetes Pod in the current or provided namespace…") [C2]  
*Partial (1):* Kubernetes and OpenShift: `pods_get` ("Get a Kubernetes Pod in the current or provided namespace with the…")  
*Not relevant (0), ranked high by BM25:* Grafana: `find_error_pattern_logs` ("Finds elevated error patterns in Loki logs"); Kubernetes and OpenShift: `pods_delete` ("Delete a Kubernetes Pod in the current or provided namespace with the…")

**H32** (3 abilities) Find good Italian restaurants near Fenway, see how long the walk is from my hotel, and put dinner at 7 on my calendar.  
*Abilities:* C1 search nearby restaurants; C2 get travel time from hotel; C3 create calendar event  
*Narrative:* Place search and travel-time from Google Maps or Travel Planner; event creation in Google Calendar. Airbnb or weather tools are not relevant.  
*Needed (2):* Apple Calendar: `Event Creation` ("Creates calendar events based on natural language input.") [C3]; Travel Planner: `searchPlaces` ("Search for places using Google Places API") [C1]; Travel Planner: `calculateRoute` ("Calculate route between two locations") [C2]  
*Partial (1):* AWS: `Search for Places Near a Location` ("Search for places near a specified location.")  
*Not relevant (0), ranked high by BM25:* Google Calendar: `find_free_time` ("Find available time slots in the calendar"); Alibaba Cloud AnalyticDB for MySQL: `execute_sql` ("Execute a SQL query in the AnalyticDB for MySQL Cluster")

**H33** (3 abilities) Something on our servers seems to be spiking; check the numbers and logs and send a ping to my phone with what you find.  
*Abilities:* C1 check server metrics; C2 check logs; C3 send phone notification  
*Narrative:* Metrics query, log inspection and a push notification (Pushover). Datadog and Grafana cover metrics and logs; Slack is not a phone push.  
*Needed (2):* Dynatrace: `execute_dql` ("Executes DQL (Dynatrace Query Language) queries to fetch events or…") [C2]; Logfire: `arbitrary_query` ("Run custom SQL queries on your OpenTelemetry traces and metrics") [C1]; Pushover: `send` ("Sends a notification via Pushover.") [C3]  
*Partial (1):* Azure: `Query logs using KQL` ("Queries logs using KQL.")  
*Not relevant (0), ranked high by BM25:* QGIS: `ping` ("Simple ping command to check server connectivity"); Tinybird: `llms-tinybird-docs` ("Contains the whole Tinybird product documentation, so you can use it…")

**H34** (3 abilities) Pull Nvidia's latest earnings call transcript and its last 30 days of stock prices, then save a note about both in my Obsidian vault.  
*Abilities:* C1 get earnings call transcript; C2 get stock price history; C3 create Obsidian note  
*Narrative:* Transcript from Octagon; prices from Financial Datasets or Octagon; note writing with obsidian-mcp. Basic Memory is only a partial alternative for C3.  
*Needed (2):* Financial Datasets: `get_historical_stock_prices` ("Gets historical stock prices for a company.") [C2]; Octagon: `octagon-transcripts-agent` ("Analyze earnings call transcripts.") [C1]; obsidian-mcp: `create-note` ("Create a new note") [C3]  
*Partial (1):* Financial Datasets: `get_current_stock_price` ("Get the current / latest price of a company.")  
*Not relevant (0), ranked high by BM25:* obsidian-mcp: `read-note` ("Read the contents of a note"); obsidian-mcp: `search-vault` ("Search notes in the vault")

**H35** (3 abilities) Take the lecture PDF in my S3 bucket, turn it into text, and make Anki flashcards out of it for my exam.  
*Abilities:* C1 retrieve PDF from S3; C2 convert PDF to markdown; C3 create Anki flashcards  
*Narrative:* S3 retrieval for C1, a document converter like Markdownify for C2, Anki card creation for C3. Google Drive is a different storage product.  
*Needed (2):* Vectorize: `extract` ("Extracts text from a document and chunks it into Markdown format.") [C2]; Anki: `add_card` ("Creates a new card in the Default Anki deck") [C3]; AWS: `s3_object_read` ("Read an object's content from S3") [C1]  
*Partial (1):* Rember: `create_flashcards` ("Creates flashcards with AI by taking a list of notes from Claude and…")  
*Not relevant (0), ranked high by BM25:* Alibaba Cloud AnalyticDB for MySQL: `execute_sql` ("Execute a SQL query in the AnalyticDB for MySQL Cluster"); AWS: `s3_bucket_delete` ("Delete an S3 bucket")

**H36** (3 abilities) I'd like a picture of how our landing page looks right now, a shareable link for it, and a heads-up to the design folks.  
*Abilities:* C1 screenshot of web page; C2 upload image for shareable link; C3 notify design team  
*Narrative:* Screenshot tool for C1, image hosting such as Gyazo or Cloudinary for C2, chat posting for C3 (Discord). Page scrapers do not produce an image.  
*Needed (2):* ScreenshotOne: `render-website-screenshot` ("Render a screenshot of a website and returns it as an image.") [C1]; Discord: `send_webhook_message` ("Send a message via webhook") [C3]  
*Partial (1):* Graphlit: `Screenshot Page` ("Takes screenshots of web pages and ingests them.")  
*Not relevant (0), ranked high by BM25:* ClickUp: `update_document_page` ("Update a document page"); iTerm MCP: `write_to_terminal` ("Writes to the active iTerm terminal, often used to run a command.…")

**H37** (3 abilities) Check the latest GitHub Actions run for my repo, pull the logs of the failing job, and post a summary in the Slack #ci channel.  
*Abilities:* C1 get latest GitHub Actions run; C2 get failed job logs; C3 post Slack summary  
*Narrative:* GitHub Actions run and log tools for C1-C2; Slack posting for C3. CircleCI and Bitrise are different CI products.  
*Needed (2):* Github Actions: `list_workflow_runs` ("List all workflow runs for a repository or a specific workflow") [C1]; Slack: `slack_post_message` ("Post a new message to a Slack channel") [C3]  
*Partial (1):* CircleCI: `get_build_failure_logs` ("Retrieves detailed failure logs from CircleCI builds. Can be used…")  
*Not relevant (0), ranked high by BM25:* GitHub: `get_pull_request_files` ("Get the list of files changed in a pull request"); GitHub: `update_pull_request_branch` ("Update a pull request branch with the latest changes from the base…")

**H38** (3 abilities) Find a cheap Airbnb in Lisbon for next month, check the weather there, and add the trip to my Apple Calendar.  
*Abilities:* C1 search Airbnb listings; C2 check weather; C3 add trip to Apple Calendar  
*Narrative:* Airbnb search for C1, forecast for C2, Apple Calendar event for C3. Google Calendar is a different product and only partially relevant.  
*Needed (2):* Airbnb: `airbnb_search` ("Search for Airbnb listings") [C1]; Apple Calendar: `Event Creation` ("Creates calendar events based on natural language input.") [C3]; mcp_weather: `get_weather_by_datetime_range` ("Retrieves weather information for a specified city between start and…") [C2]  
*Partial (1):* Airbnb: `airbnb_listing_details` ("Get detailed information about a specific Airbnb listing")  
*Not relevant (0), ranked high by BM25:* Google Calendar: `find_free_time` ("Find available time slots in the calendar"); Apple Calendar: `Calendar Management` ("Manages and provides information about available calendars.")

**H39** (3 abilities) Work out how much my cloud bill went up this month, find what's responsible, and write it up in a document my boss can read.  
*Abilities:* C1 analyze cloud spend by month; C2 find which resources drive cost; C3 write a document  
*Narrative:* Cost data from AWS Cost Explorer, resource inspection through AWS Resources Operations, and a document tool such as Outline. Azure tools are the wrong cloud.  
*Needed (2):* AWS: `Analyze and Visualize Costs` ("Analyze and visualize AWS costs.") [C1]; ClickUp: `create_document` ("Create a document") [C3]  
*Partial (1):* AWS Cost Explorer: `get_ec2_spend_last_day` ("Retrieves EC2 spending data for the previous day")  
*Not relevant (0), ranked high by BM25:* Alibaba Cloud AnalyticDB for MySQL: `execute_sql` ("Execute a SQL query in the AnalyticDB for MySQL Cluster"); ClickUp: `get_document` ("Get a document")

**H40** (3 abilities) Search Exa for recent articles on vector databases, extract the text of the top three pages with Tavily, and save a summary in Basic Memory.  
*Abilities:* C1 web search; C2 extract page content; C3 save notes to memory  
*Narrative:* Search with Exa, page extraction with Tavily or similar, persistent notes with Basic Memory. Memory or mem0 are only partially relevant for C3.  
*Needed (2):* Exa: `web_search_exa` ("Performs real-time web searches with optimized results and content…") [C1]; Exa: `crawling` ("Extracts content from specific URLs, useful for reading articles,…") [C2]; Basic Memory: `write_note` ("Create or update notes in the knowledge base.") [C3]  
*Partial (1):* AgentQL: `extract-web-data` ("Extracts structured data from a given URL using a prompt to describe…")  
*Not relevant (0), ranked high by BM25:* Exa: `wikipedia_search_exa` ("Search and retrieve information from Wikipedia articles on specific…"); Basic Memory: `search_notes` ("Search across the knowledge base.")

**H41** (4 abilities) Pull this week's orders from Shopify, total the revenue with the calculator, put the rows in a Google Sheet, and email the sheet link to my accountant.  
*Abilities:* C1 list recent Shopify orders; C2 sum totals; C3 write rows to Google Sheets; C4 email link  
*Narrative:* Shopify orders for C1, Calculator for C2, Google Sheets write for C3, Gmail send for C4. Stripe or Xero are different data sources.  
*Needed (2):* Calculator: `calculate` ("Calculates/evaluates the given expression.") [C2]; Google Sheets: `update_cells` ("Writes data to a specific range. Overwrites existing data.") [C3]; Shopify: `get-orders` ("Get orders with optional filtering") [C1]  
*Partial (1):* Google Sheets: `share_spreadsheet` ("Shares a spreadsheet with specified users/emails and roles.")  
*Not relevant (0), ranked high by BM25:* Google Sheets: `sheetData` ("Reads cell values from a sheet and range (or whole sheet)."); Google Sheets: `get_sheet_data` ("Reads data from a range in a sheet.")

**H42** (4 abilities) Go through today's messages in #bugs on Slack, make a Linear ticket for each real bug, reply in the thread with the link, and remind me tomorrow in Todoist.  
*Abilities:* C1 read Slack channel messages; C2 create Linear issues; C3 reply in thread; C4 create reminder  
*Narrative:* Slack read and reply for C1 and C3, Linear creation for C2, Todoist task for C4. Discord and Jira are different products.  
*Needed (2):* Linear: `linear_create_issue` ("Create a new Linear issue.") [C2]; Slack: `conversations_history` ("Get messages from the channel by channelID") [C1]; Slack: `slack_reply_to_thread` ("Reply to a specific message thread") [C3]  
*Partial (1):* Dynatrace: `send_slack_message` ("Sends Slack messages using the Slack Connector.")  
*Not relevant (0), ranked high by BM25:* Slack: `slack_get_thread_replies` ("Get all replies in a message thread"); Linear (Go): `linear_update_issue` ("Updates an existing Linear issue's properties.")

**H43** (4 abilities) I want to plan a week in Lisbon: somewhere to sleep, how far things are from each other, things worth seeing, and all of it written up in a doc.  
*Abilities:* C1 search places to stay; C2 get travel times between places; C3 find things to see; C4 write notes into a document  
*Narrative:* Lodging search, map distances, web search and document creation. NS train and weather tools are not needed for any step.  
*Needed (2):* Airbnb: `airbnb_search` ("Search for Airbnb listings") [C1]; Google Custom Search: `search` ("Perform web searches using Google Custom Search API.") [C3]; Monday.com: `monday-create-doc` ("Creates a new document in Monday.com") [C4]  
*Partial (1):* AWS: `Search for Places Near a Location` ("Search for places near a specified location.")  
*Not relevant (0), ranked high by BM25:* AWS S3: `ListObjectsV2` ("Returns some or all (up to 1,000) of the objects in a bucket with…"); VolcEngine TOS: `list_objects` ("Returns some or all (up to 1,000) of the objects in a bucket with…")

**H44** (4 abilities) Take a screenshot of our competitor's pricing page, scrape its text with Firecrawl, compare with our plans in Airtable, and message the result on Telegram.  
*Abilities:* C1 screenshot competitor page; C2 scrape its text; C3 read Airtable plan records; C4 message on Telegram  
*Narrative:* Screenshot for C1, Firecrawl for C2, Airtable read for C3, Telegram send for C4. Slack and Discord are other chat products.  
*Needed (2):* Firecrawl: `firecrawl_scrape` ("Scrape content from a single URL with advanced options.") [C2]; Graphlit: `Screenshot Page` ("Takes screenshots of web pages and ingests them.") [C1]; Airtable: `search_records` ("Search for records containing specific text") [C3]  
*Partial (1):* Firecrawl: `firecrawl_crawl` ("Start an asynchronous crawl with advanced options.")  
*Not relevant (0), ranked high by BM25:* Telegram: `get_last_interaction` ("Get the most recent message with a contact."); AWS: `File Access with Text and Binary Support` ("Access files with text and binary support.")

**H45** (4 abilities) Take my latest Strava runs, work out my average pace, make a chart of it, and drop it into a note in Obsidian.  
*Abilities:* C1 get recent Strava runs; C2 compute average pace; C3 draw a chart; C4 save to Obsidian  
*Narrative:* Strava activities for C1, Calculator for C2, a chart server for C3, Obsidian note for C4. Chess or soccer data servers are unrelated.  
*Needed (2):* obsidian-mcp: `create-note` ("Create a new note") [C4]; QuickChart: `generate_chart` ("Generate a chart URL using QuickChart.io") [C3]; Strava: `get-recent-activities` ("Fetches the authenticated user's recent activities.") [C1]  
*Partial (1):* StarRocks: `query_and_plotly_chart` ("Executes a SQL query, loads the results into a Pandas DataFrame, and…")  
*Not relevant (0), ranked high by BM25:* Strava: `export-route-gpx` ("Exports a specific route in GPX format and saves it locally."); Strava: `export-route-tcx` ("Exports a specific route in TCX format and saves it locally.")

**H46** (5 abilities) Something's wrong in production: find the errors, check the numbers, see what changed recently in the code, open a ticket, and warn the team.  
*Abilities:* C1 find recent errors; C2 check metrics; C3 check recent code changes; C4 open ticket; C5 alert team chat  
*Narrative:* Errors (Sentry), metrics (Prometheus or Datadog), commits (GitHub or Git), ticket (Atlassian), chat alert (Discord). Planning or database servers are not relevant.  
*Needed (2):* Dynatrace: `send_slack_message` ("Sends Slack messages using the Slack Connector.") [C5]; Grafana: `query_loki_logs` ("Query and retrieve logs using LogQL (either log or metric queries)") [C1]; Logfire: `arbitrary_query` ("Run custom SQL queries on your OpenTelemetry traces and metrics") [C2]  
*Partial (1):* Grafana: `find_slow_requests` ("Finds slow requests from the relevant tempo datasources")  
*Not relevant (0), ranked high by BM25:* code-executor: `check_installed_packages` ("Checks if packages are already installed in the environment."); Kubernetes and OpenShift: `pods_list_in_namespace` ("List all the Kubernetes pods in the specified namespace in the…")

**H47** (5 abilities) Find arXiv papers on dense retrieval, get BibTeX entries from DBLP, write notes in Obsidian, make Anki cards from the key ideas, and add a Google Task to read them.  
*Abilities:* C1 search arXiv; C2 get DBLP BibTeX; C3 write Obsidian note; C4 create Anki cards; C5 add Google Tasks reminder  
*Narrative:* arXiv search via Scholarly, DBLP for citations, Obsidian for notes, Anki for cards, Google Tasks for the reminder. Todoist is a different task app.  
*Needed (2):* Anki: `add_card` ("Creates a new card in the Default Anki deck") [C4]; DPLP: `export_bibtex` ("Export BibTeX entries directly from DBLP to a local file.") [C2]; Google Tasks: `create` ("Create a new task in Google Tasks") [C5]  
*Partial (1):* Exa: `research_paper_search` ("Specialized search focused on academic papers and research content.")  
*Not relevant (0), ranked high by BM25:* Anki: `get_new_cards` ("Returns n number of cards from new"); Anki: `update_cards` ("Marks cards with given card IDs as answered and gives them an ease…")

**H48** (5 abilities) A customer says they were charged twice. Find the charge in Stripe, refund the duplicate, check their HubSpot contact, email an apology, and add a follow-up to Todoist.  
*Abilities:* C1 find customer charge in Stripe; C2 refund duplicate charge; C3 look up contact in HubSpot; C4 email apology; C5 create follow-up task  
*Narrative:* Stripe lookup and refund, HubSpot contact lookup, Gmail send, Todoist task. Intercom is read-only support data and only partially relevant.  
*Needed (2):* Stripe: `createRefund` ("Creates a new refund in Stripe.") [C2]; Stripe: `charge_list` ("List recent charges") [C1]; Todoist: `todoist_create_task` ("Create new tasks with various attributes.") [C5]  
*Partial (1):* Stripe: `listCustomers` ("Lists all customers in Stripe.")  
*Not relevant (0), ranked high by BM25:* HubSpot: `hubspot_create_contact` ("Create contacts with duplicate prevention"); Stripe: `createCustomer` ("Creates a new customer in Stripe.")

**H49** (5 abilities) I want to turn that talk I watched on YouTube into a short narrated slideshow video and get a link I can share.  
*Abilities:* C1 get transcript of a video; C2 turn text into narration audio; C3 generate images; C4 edit them into a video; C5 upload for a link  
*Narrative:* YouTube transcript, ElevenLabs speech, image generation, a video editor and Cloudinary upload for the link. DaVinci Resolve is only a partial alternative for C4.  
*Needed (2):* Image Generation: `generate_image` ("Generates images using the Flux model based on text prompts.") [C3]; Placid.app: `placid_generate_video` ("Generate videos by combining Placid templates with dynamic content…") [C4]; YouTube: `transcripts.getTranscript` ("Retrieve the transcript of a video, supporting multiple languages.") [C1]  
*Partial (1):* Kagi Search: `summarizer` ("Generates a summary of the content, such as a video, based on the URL…")  
*Not relevant (0), ranked high by BM25:* iOS Simulator: `processInstruction` ("Processes a natural language instruction and performs the…"); iTerm MCP: `send_control_character` ("Sends a control character to the active iTerm terminal.")

**H50** (5 abilities) Query last month's refunds from our Snowflake warehouse, chart them by day with QuickChart, upload the chart to Gyazo, send the link on Telegram, and create a ClickUp review task.  
*Abilities:* C1 run Snowflake SQL; C2 chart results; C3 upload chart image; C4 post link on Telegram; C5 create ClickUp task  
*Narrative:* Snowflake SQL, QuickChart, Gyazo upload, Telegram message, ClickUp task. Vega-Lite is a partial alternative chart tool for C2.  
*Needed (2):* Gyazo: `gyazo_upload` ("Upload an image to Gyazo") [C3]; ClickUp: `create_task` ("Create a task") [C5]; QuickChart: `generate_chart` ("Generate a chart URL using QuickChart.io") [C2]  
*Partial (1):* ClickHouse: `run_select_query` ("Execute SQL queries on your ClickHouse cluster.")  
*Not relevant (0), ranked high by BM25:* Xero-mcp-server: `list_accounts` ("Retrieves the full chart of accounts"); ClickUp: `create_task_comment` ("Add a comment to a task")
