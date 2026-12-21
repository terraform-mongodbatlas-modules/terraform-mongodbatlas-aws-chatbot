## (Unreleased)

BREAKING CHANGES:

* module: Removes `chatbot.db_access.collection_name` and the extra-apps collection grant, because the database user now always has its role on the whole database so the chat profile dropdown can read every registered collection ([#59](https://github.com/terraform-mongodbatlas-modules/terraform-mongodbatlas-aws-chatbot/pull/59))

NOTES:

* module: Deployments created before this fix replace `prepare_build_dirs` and `render_assets` once, because the artifacts root is now a replacement trigger ([#54](https://github.com/terraform-mongodbatlas-modules/terraform-mongodbatlas-aws-chatbot/pull/54))
* module: Renames the CloudFront VPC origin to include its load balancer region, so an existing deployment must replace that origin once with `terraform apply -replace`; CloudFront rejects a rename while a distribution uses the origin ([#59](https://github.com/terraform-mongodbatlas-modules/terraform-mongodbatlas-aws-chatbot/pull/59))
* module: Stores ingest state per chunks collection (`chunks_ingest_state`) so two profiles do not skip each other's files; the first start after upgrade re-ingests every document and the old `ingest_state` collection can be dropped ([#59](https://github.com/terraform-mongodbatlas-modules/terraform-mongodbatlas-aws-chatbot/pull/59))
* provider/mongodbatlas: Requires minimum version 2.22.0 ([#70](https://github.com/terraform-mongodbatlas-modules/terraform-mongodbatlas-aws-chatbot/pull/70))

ENHANCEMENTS:

* module: Adds `chatbot.llm_max_snippets` to set how many of the retrieved chunks the model reads for each answer ([#57](https://github.com/terraform-mongodbatlas-modules/terraform-mongodbatlas-aws-chatbot/pull/57))
* module: Adds `overrides.build_artifacts_dir` to place the generated `.build` and `.render` trees, so two module calls in one working directory keep separate artifacts ([#54](https://github.com/terraform-mongodbatlas-modules/terraform-mongodbatlas-aws-chatbot/pull/54))
* module: Adds a `_chatbot_profiles` registry with one document per chat profile, storing that corpus's label, demo questions, and system prompt, plus `hybrid-search register` to register a collection ([#59](https://github.com/terraform-mongodbatlas-modules/terraform-mongodbatlas-aws-chatbot/pull/59))
* module: Adds a `corpus.yaml` manifest and `hybrid-search register-corpus` (plus `just register-corpus`) so a corpus directory registers as a chat profile in one command, and lets `just dump-local-env` and the local compose carry `chatbot.system_prompt` to the app ([#59](https://github.com/terraform-mongodbatlas-modules/terraform-mongodbatlas-aws-chatbot/pull/59))
* module: Adds optional reranking of the hybrid search results with `$rerank` through `chatbot.rerank_results`, with a "Rerank results" switch in the chat settings ([#57](https://github.com/terraform-mongodbatlas-modules/terraform-mongodbatlas-aws-chatbot/pull/57))
* module: Keeps the earlier questions and answers of a chat session and sends the most recent turns to the model with each new question, with `chatbot.llm_history_turns` to set how many ([#57](https://github.com/terraform-mongodbatlas-modules/terraform-mongodbatlas-aws-chatbot/pull/57))
* module: Lets a visitor pick a registered chunks collection from a chat profile dropdown, with the default profile keeping the bundled corpus behavior ([#59](https://github.com/terraform-mongodbatlas-modules/terraform-mongodbatlas-aws-chatbot/pull/59))
* module: Restates a follow-up as a standalone question before the search runs and shows the text it searched for, with a "Rewrite follow-ups" switch in the chat settings and `chatbot.rewrite_system_prompt` to change the prompt it uses ([#57](https://github.com/terraform-mongodbatlas-modules/terraform-mongodbatlas-aws-chatbot/pull/57))
* module: Retries index creation on startup, drops and recreates `FAILED` indexes, records the startup error on the default profile document, and adds `hybrid-search index-create --recreate` ([#59](https://github.com/terraform-mongodbatlas-modules/terraform-mongodbatlas-aws-chatbot/pull/59))

BUG FIXES:

* module: Lists only the sources the answer was written from below each answer, not every retrieved file ([#57](https://github.com/terraform-mongodbatlas-modules/terraform-mongodbatlas-aws-chatbot/pull/57))
* module: Rebuilds the app image when the ECR repository changes, so deploying into another AWS region pushes the image instead of leaving the ECS service unable to pull it ([#59](https://github.com/terraform-mongodbatlas-modules/terraform-mongodbatlas-aws-chatbot/pull/59))
* module: Replaces the CloudFront VPC origin when its load balancer changes, instead of failing on an origin that a distribution still references ([#59](https://github.com/terraform-mongodbatlas-modules/terraform-mongodbatlas-aws-chatbot/pull/59))
* module: Reports an index the app has not created as `MISSING` instead of `PENDING`, so a failed startup no longer looks like a build that never finishes ([#59](https://github.com/terraform-mongodbatlas-modules/terraform-mongodbatlas-aws-chatbot/pull/59))
* module: Writes build artifacts under the caller's root so `terraform init` no longer deletes the render and archive inputs ([#54](https://github.com/terraform-mongodbatlas-modules/terraform-mongodbatlas-aws-chatbot/pull/54))

## 0.2.0 (October 29, 2026)

NOTES:

* module: Documents why a small input change replaces the app secret version and the ECS task definition ([#26](https://github.com/terraform-mongodbatlas-modules/terraform-mongodbatlas-aws-chatbot/pull/26))
* provider/mongodbatlas: Requires minimum version 2.18.0 ([#34](https://github.com/terraform-mongodbatlas-modules/terraform-mongodbatlas-aws-chatbot/pull/34))

ENHANCEMENTS:

* example: Adds a healthcare corpus example that replaces the bundled docs with `document_dirs` ([#38](https://github.com/terraform-mongodbatlas-modules/terraform-mongodbatlas-aws-chatbot/pull/38))
* module: Adds `overrides.project_id` to deploy into an existing Atlas project and `overrides.cluster.advanced_configuration` to pass the cluster's advanced settings through ([#29](https://github.com/terraform-mongodbatlas-modules/terraform-mongodbatlas-aws-chatbot/pull/29))
* module: Adds a grouped `resource_ids` output with the Atlas project, cluster, per-region app security group, VPC, and private subnets, and the shared Atlas-AWS integration role ([#36](https://github.com/terraform-mongodbatlas-modules/terraform-mongodbatlas-aws-chatbot/pull/36))
* module: Answers only from the retrieved context in the bundled chatbot app and declines when the context is insufficient ([#26](https://github.com/terraform-mongodbatlas-modules/terraform-mongodbatlas-aws-chatbot/pull/26))
* module: Shows each retrieved chunk as its own collapsed step in the chat app, so a viewer opens only the chunk they need ([#26](https://github.com/terraform-mongodbatlas-modules/terraform-mongodbatlas-aws-chatbot/pull/26))
* module: Updates the Atlas module pins to v1 ([#34](https://github.com/terraform-mongodbatlas-modules/terraform-mongodbatlas-aws-chatbot/pull/34))

BUG FIXES:

* module: Renders retrieved chunk previews in a code fence so fenced blocks and image references no longer break the chat app output ([#26](https://github.com/terraform-mongodbatlas-modules/terraform-mongodbatlas-aws-chatbot/pull/26))
* module: Shortens plan snapshot paths so Windows can clone the module without exceeding the path length limit ([#25](https://github.com/terraform-mongodbatlas-modules/terraform-mongodbatlas-aws-chatbot/pull/25))

## 0.1.0 (October 19, 2026)

NOTES:

* module: Adds the vendored hybrid-search chatbot app at chatbot/ with unit and integration test tiers ([#2](https://github.com/terraform-mongodbatlas-modules/terraform-mongodbatlas-aws-chatbot/pull/2))
* module: Composes the Atlas, app infrastructure, and CodeBuild image pipeline into one root-module deployment ([#3](https://github.com/terraform-mongodbatlas-modules/terraform-mongodbatlas-aws-chatbot/pull/3))
* module: Documents the captured least-privilege deployer policy and the permissions boundary ([#12](https://github.com/terraform-mongodbatlas-modules/terraform-mongodbatlas-aws-chatbot/pull/12))
* module: Documents the module and assembles the bundled corpus from the repository docs ([#6](https://github.com/terraform-mongodbatlas-modules/terraform-mongodbatlas-aws-chatbot/pull/6))

ENHANCEMENTS:

* example: Adds the minimal single-file deployment example ([#6](https://github.com/terraform-mongodbatlas-modules/terraform-mongodbatlas-aws-chatbot/pull/6))
* module: Adds `overrides.permissions_boundary`, applied to every IAM role the module creates ([#12](https://github.com/terraform-mongodbatlas-modules/terraform-mongodbatlas-aws-chatbot/pull/12))
* module: Adds per-app runtime handles and database access to the chatbot and extra_apps outputs ([#3](https://github.com/terraform-mongodbatlas-modules/terraform-mongodbatlas-aws-chatbot/pull/3))
* module: Creates the CodeBuild CloudWatch log group so `terraform destroy` removes it ([#12](https://github.com/terraform-mongodbatlas-modules/terraform-mongodbatlas-aws-chatbot/pull/12))
* module: Keeps the demo starter questions in list order and bundles the make-it-your-own guide ([#6](https://github.com/terraform-mongodbatlas-modules/terraform-mongodbatlas-aws-chatbot/pull/6))
* module: Tags every resource the module creates, including the build resources and the edge listener and rule ([#12](https://github.com/terraform-mongodbatlas-modules/terraform-mongodbatlas-aws-chatbot/pull/12))
