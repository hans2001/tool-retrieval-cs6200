### D.1 Development requests (5 of 25)

**Q01** (single) find the Q3 planning doc I saved in my drive last week  
*Abilities:* C1 search files in cloud storage  
*Narrative:* The user wants the agent to find a "Q3 planning doc" saved last week. “My drive” most likely means Google Drive (“My Drive” is its root folder). Relevant: tools that search or list files in Google Drive, ideally by name or modified date. Not relevant: tools for other storage (local disk, other doc apps), and tools that run commands or write/delete data.  
*Needed (2):* Google Drive: `search` ("Search for files in Google Drive") [C1]  
*Partial (1):* Google Sheets: `list_spreadsheets` ("Lists spreadsheets in the configured Drive folder (Service Account)…") [C1]  
*Not relevant (0), ranked high by BM25:* AWS Athena: `list_saved_queries` ("List all saved (named) queries in Athena"); Google Calendar: `find_free_time` ("Find available time slots in the calendar")

**Q03** (single) show me which tables exist in our postgres database  
*Abilities:* C1 list database tables  
*Narrative:* The user wants the agent to return a full list of table names in their Postgres database. Tools that can get table names from a Postgres database are relevant; tools for other databases, or tools that return something other than table names, are not.  
*Needed (2):* PostgreSQL: `query` ("Execute read-only SQL queries against the connected database") [C1]  
*Partial (1):* Azure: `List and query databases` ("Lists and queries databases within an Azure Database for PostgreSQL -…") [C1]  
*Not relevant (0), ranked high by BM25:* Azure: `List tables in a Kusto database` ("Lists tables within a Kusto database."); ClickHouse: `list_tables` ("List all tables in a database.")

**Q07** (multi) pull last month's sales numbers from our database and put them in a spreadsheet  
*Abilities:* C1 run SQL query; C2 write spreadsheet rows  
*Narrative:* The user wants last month's sales data copied from a company database into a spreadsheet, so the agent needs both a tool that runs a read query on a SQL database and a tool that writes rows into a spreadsheet. Tools that only create or share a spreadsheet help with setup but don't move the data. Tools for unrelated "monthly" data are not relevant.  
*Needed (2):* ClickHouse: `run_select_query` ("Execute SQL queries on your ClickHouse cluster.") [C1]; Google Sheets: `add_rows` ("Appends rows to the end of a sheet (after the last row with data).") [C2]  
*Partial (1):* Couchbase: `run_sqlpp_query` ("Run a SQL++ query on a specified scope. The `READ_ONLY_QUERY_MODE`…") [C1]  
*Not relevant (0), ranked high by BM25:* Chess.com: `get_player_games_by_month` ("Get a player's games for a specific month from Chess.com"); Okta: `get_user_last_location` ("Retrieves the last known location and login information for a user…")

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

### D.2 Held-out requests (5 of 50)

**H01** (0 abilities) Post a tweet on X announcing our v2.0 release and include the changelog link.  
*Abilities:* none (NO-TOOL CHECK)  
*Narrative:* Needs posting to X/Twitter; no listed server publishes to X. Slack, Discord, Telegram and web scrapers are not relevant, so nothing in the catalogue fits.  
*Needed (2):* none (no tool in the catalogue can serve it)  
*Partial (1):* Graphlit: `Twitter/X` ("Sends notifications to Twitter/X.")  
*Not relevant (0), ranked high by BM25:* DevHub: `create_blog_post` ("Creates a new blog post. The content should be in HTML format and…"); Graphlit: `Twitter/X` ("Connects to Twitter/X to ingest tweets and media.")

**H12** (1 abilities) What time is it in Hong Kong when it's 3pm Friday in New York? I need to tell my manager.  
*Abilities:* C1 convert time between timezones  
*Narrative:* Timezone conversion; the Time server is relevant. Calendar tools are not needed.  
*Needed (2):* Time: `convert_time` ("Convert time between timezones.") [C1]  
*Partial (1):* Travel Planner: `getTimeZone` ("Get timezone information for a location")  
*Not relevant (0), ranked high by BM25:* Tinybird: `llms-tinybird-docs` ("Contains the whole Tinybird product documentation, so you can use it…"); lsp-mcp: `close_document` ("Closes a file in the LSP server when you're done working with it.")

**H29** (2 abilities) Help me find the quickest way from Amsterdam Centraal to Utrecht tomorrow and tell me whether it will rain.  
*Abilities:* C1 plan train journey; C2 check weather  
*Narrative:* Train journey planning with NS; weather lookup with mcp_weather. Google Maps is only partially relevant for the rail route.  
*Needed (2):* NS Travel Information: `Journey Planning` ("Finds optimal travel routes with transfers and real-time updates.") [C1]; mcp_weather: `get_weather_by_datetime_range` ("Retrieves weather information for a specified city between start and…") [C2]  
*Partial (1):* AWS: `Calculate Routes Between Locations` ("Calculate routes between locations with turn-by-turn directions.")  
*Not relevant (0), ranked high by BM25:* Bitrise: `me` ("Get info from the currently authenticated user account"); Telegram: `get_me` ("Get your user info.")

**H33** (3 abilities) Something on our servers seems to be spiking; check the numbers and logs and send a ping to my phone with what you find.  
*Abilities:* C1 check server metrics; C2 check logs; C3 send phone notification  
*Narrative:* Metrics query, log inspection and a push notification (Pushover). Datadog and Grafana cover metrics and logs; Slack is not a phone push.  
*Needed (2):* Dynatrace: `execute_dql` ("Executes DQL (Dynatrace Query Language) queries to fetch events or…") [C2]; Logfire: `arbitrary_query` ("Run custom SQL queries on your OpenTelemetry traces and metrics") [C1]; Pushover: `send` ("Sends a notification via Pushover.") [C3]  
*Partial (1):* Azure: `Query logs using KQL` ("Queries logs using KQL.")  
*Not relevant (0), ranked high by BM25:* QGIS: `ping` ("Simple ping command to check server connectivity"); Tinybird: `llms-tinybird-docs` ("Contains the whole Tinybird product documentation, so you can use it…")

**H46** (5 abilities) Something's wrong in production: find the errors, check the numbers, see what changed recently in the code, open a ticket, and warn the team.  
*Abilities:* C1 find recent errors; C2 check metrics; C3 check recent code changes; C4 open ticket; C5 alert team chat  
*Narrative:* Errors (Sentry), metrics (Prometheus or Datadog), commits (GitHub or Git), ticket (Atlassian), chat alert (Discord). Planning or database servers are not relevant.  
*Needed (2):* Dynatrace: `send_slack_message` ("Sends Slack messages using the Slack Connector.") [C5]; Grafana: `query_loki_logs` ("Query and retrieve logs using LogQL (either log or metric queries)") [C1]; Logfire: `arbitrary_query` ("Run custom SQL queries on your OpenTelemetry traces and metrics") [C2]  
*Partial (1):* Grafana: `find_slow_requests` ("Finds slow requests from the relevant tempo datasources")  
*Not relevant (0), ranked high by BM25:* code-executor: `check_installed_packages` ("Checks if packages are already installed in the environment."); Kubernetes and OpenShift: `pods_list_in_namespace` ("List all the Kubernetes pods in the specified namespace in the…")
