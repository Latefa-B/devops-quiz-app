import json
from datetime import datetime, timedelta, timezone
from app import db
from app.models import User, Question, Attempt, CategoryScore

CATEGORIES = ['kubernetes', 'aws', 'terraform', 'docker', 'cicd']

DEMO_STUDENTS = [
    {'username': 'aisha_r',  'name': 'Aisha Rahman',
     'scores': {'kubernetes': 85, 'aws': 72, 'terraform': 68, 'docker': 91, 'cicd': 80}},
    {'username': 'marcus_w', 'name': 'Marcus Webb',
     'scores': {'kubernetes': 94, 'aws': 88, 'terraform': 92, 'docker': 96, 'cicd': 90}},
    {'username': 'priya_n',  'name': 'Priya Nair',
     'scores': {'kubernetes': 78, 'aws': 93, 'terraform': 71, 'docker': 84, 'cicd': 89}},
    {'username': 'carlos_m', 'name': 'Carlos Mendez',
     'scores': {'kubernetes': 72, 'aws': 65, 'terraform': 80, 'docker': 75, 'cicd': 70}},
    {'username': 'jordan_k', 'name': 'Jordan Kim',
     'scores': {'kubernetes': 55, 'aws': 60, 'terraform': 48, 'docker': 70, 'cicd': 63}},
]

QUESTIONS = [
    # ── KUBERNETES ──────────────────────────────
    {'category':'kubernetes','difficulty':'easy',
     'question':'What Kubernetes object ensures a specified number of pod replicas are running at all times?',
     'options':['Service','ConfigMap','Deployment','Namespace'],'answer_index':2,
     'explanation':'A Deployment manages a ReplicaSet which ensures the desired number of pod replicas are always running, restarting them automatically if they crash.'},
    {'category':'kubernetes','difficulty':'medium',
     'question':'What does IRSA stand for in the context of AWS EKS?',
     'options':['IAM Role Service Account','IAM Roles for Service Accounts','Internal Role Security Auth','Integrated Role System Access'],'answer_index':1,
     'explanation':'IRSA (IAM Roles for Service Accounts) lets Kubernetes pods assume IAM roles without storing credentials. The pod gets a short-lived token exchanged for AWS credentials via the OIDC provider.'},
    {'category':'kubernetes','difficulty':'medium',
     'question':'Which Kubernetes object type is best suited for running a database migration that should execute once and then stop?',
     'options':['Deployment','DaemonSet','Job','StatefulSet'],'answer_index':2,
     'explanation':'A Kubernetes Job creates one or more pods and ensures they complete successfully. Unlike a Deployment, a Job stops after completion — perfect for database migrations.'},
    {'category':'kubernetes','difficulty':'hard',
     'question':'In a Kubernetes Ingress, what does the "rewrite-target: /" annotation do?',
     'options':['Redirects all traffic to the root path','Strips the path prefix before forwarding to the backend','Forces HTTPS on all requests','Sets the default backend service'],'answer_index':1,
     'explanation':'nginx.ingress.kubernetes.io/rewrite-target: / strips the matched path prefix when forwarding to the backend. So /api/health becomes /health on the backend service.'},
    {'category':'kubernetes','difficulty':'easy',
     'question':'What is the difference between a ClusterIP and a LoadBalancer service type?',
     'options':['ClusterIP is for databases, LoadBalancer is for web apps','ClusterIP is internal only, LoadBalancer provisions a cloud load balancer and gets an external IP','ClusterIP uses TCP, LoadBalancer uses HTTP','There is no difference'],'answer_index':1,
     'explanation':'ClusterIP is only reachable from inside the cluster. LoadBalancer provisions an external cloud load balancer (e.g. AWS NLB) and assigns a public IP or hostname.'},

    # ── AWS ─────────────────────────────────────
    {'category':'aws','difficulty':'easy',
     'question':'What does RDS stand for in AWS?',
     'options':['Remote Data Storage','Relational Database Service','Redundant Disk System','Resource Distribution Service'],'answer_index':1,
     'explanation':'Amazon RDS (Relational Database Service) is a managed service that makes it easy to set up, operate, and scale relational databases in the cloud.'},
    {'category':'aws','difficulty':'medium',
     'question':'Why should an RDS database be placed in a private subnet?',
     'options':['Private subnets are faster than public subnets','To reduce costs','So it is not directly accessible from the internet, only from within the VPC','RDS requires private subnets for licensing reasons'],'answer_index':2,
     'explanation':'A database in a private subnet has no public IP, so it cannot be reached directly from the internet. Only resources inside the same VPC (like your EKS pods) can connect to it. This is fundamental to database security.'},
    {'category':'aws','difficulty':'medium',
     'question':'What is the purpose of AWS Secrets Manager in a Kubernetes application?',
     'options':['It manages Kubernetes RBAC secrets','It stores and rotates sensitive values like database passwords so they are never hardcoded in code or containers','It encrypts your Docker images','It manages AWS access keys only'],'answer_index':1,
     'explanation':'Secrets Manager stores sensitive values (passwords, API keys, connection strings) securely, rotates them automatically, and lets your application retrieve them at runtime via API — no hardcoded secrets anywhere.'},
    {'category':'aws','difficulty':'hard',
     'question':'What are the required subnet tags for the AWS Load Balancer Controller to create an internet-facing ALB?',
     'options':['kubernetes.io/role/lb: 1','kubernetes.io/role/elb: 1 on public subnets','aws.alb/public: true','eks.amazonaws.com/role: alb'],'answer_index':1,
     'explanation':'The AWS Load Balancer Controller looks for kubernetes.io/role/elb: 1 on public subnets to know where to create internet-facing load balancers. Missing this tag is one of the most common deployment issues.'},
    {'category':'aws','difficulty':'easy',
     'question':'What is the purpose of a NAT Gateway in a VPC?',
     'options':['It connects your VPC to another VPC','It lets resources in private subnets reach the internet without being publicly accessible','It encrypts all traffic leaving the VPC','It replaces the Internet Gateway'],'answer_index':1,
     'explanation':'A NAT Gateway allows outbound internet traffic from private subnets (e.g., pulling Docker images, downloading updates) while blocking inbound traffic from the internet.'},

    # ── TERRAFORM ───────────────────────────────
    {'category':'terraform','difficulty':'easy',
     'question':'What command shows you what Terraform will do before actually doing it?',
     'options':['terraform check','terraform preview','terraform plan','terraform dry-run'],'answer_index':2,
     'explanation':'terraform plan shows the execution plan — what will be created, changed, or destroyed — without making any actual changes. Always run plan before apply.'},
    {'category':'terraform','difficulty':'medium',
     'question':'In Terraform, what is the purpose of the "count" meta-argument?',
     'options':['It counts the number of existing resources','It creates multiple instances of a resource using the same configuration block','It limits the number of API calls','It sets the resource creation timeout'],'answer_index':1,
     'explanation':'count = 3 creates 3 identical resources numbered 0, 1, 2. You reference them with resource_name[count.index]. It is commonly used to create multiple subnets or availability zones.'},
    {'category':'terraform','difficulty':'medium',
     'question':'What is the difference between terraform.tfvars and variables.tf?',
     'options':['They are the same file','variables.tf declares variables and their types; terraform.tfvars provides the actual values','variables.tf is for production, terraform.tfvars is for development','terraform.tfvars is encrypted, variables.tf is plain text'],'answer_index':1,
     'explanation':'variables.tf declares variable names, types, descriptions, and default values. terraform.tfvars (or .auto.tfvars) provides the actual values for those variables — especially useful for environment-specific configuration.'},
    {'category':'terraform','difficulty':'hard',
     'question':'What happens to resources NOT in your Terraform configuration when you run terraform apply?',
     'options':['They are destroyed','Nothing — Terraform only manages resources it created','They are imported automatically','Terraform throws an error'],'answer_index':1,
     'explanation':'Terraform only manages resources it knows about — those in its state file. Resources created outside Terraform (manually in the console) are ignored unless you run terraform import to bring them under management.'},
    {'category':'terraform','difficulty':'easy',
     'question':'What does "terraform init" do?',
     'options':['Creates your first resource','Downloads provider plugins and initialises the backend','Validates your configuration syntax','Connects to AWS'],'answer_index':1,
     'explanation':'terraform init downloads the required provider plugins (e.g. hashicorp/aws), initialises the backend for state storage, and prepares the working directory. Must be run before plan or apply.'},

    # ── DOCKER ──────────────────────────────────
    {'category':'docker','difficulty':'easy',
     'question':'What is the difference between a Docker image and a Docker container?',
     'options':['They are the same thing','An image is the blueprint; a container is a running instance of that image','An image runs in the cloud; a container runs locally','Images are for Linux; containers are for Windows'],'answer_index':1,
     'explanation':'A Docker image is an immutable blueprint containing your application code and dependencies. A container is a running instance of that image — you can run many containers from the same image.'},
    {'category':'docker','difficulty':'medium',
     'question':'What is the benefit of a multi-stage Docker build?',
     'options':['It builds the image faster by using parallel stages','It produces a smaller final image by only copying compiled artifacts from the build stage into a minimal runtime image','It allows building for multiple operating systems simultaneously','It enables Docker Compose to run stages in parallel'],'answer_index':1,
     'explanation':'Multi-stage builds use a large SDK image to compile code, then copy only the output into a minimal runtime image. The final image can be 3-10x smaller and does not contain build tools, compilers, or development dependencies.'},
    {'category':'docker','difficulty':'medium',
     'question':'Why should you copy requirements.txt before copying application code in a Dockerfile?',
     'options':['Requirements must be installed before code can run','Docker layer caching: if requirements.txt has not changed, the pip install layer is cached and rebuilds are much faster','It is a security requirement','There is no reason — it does not matter'],'answer_index':1,
     'explanation':'Docker builds images in layers. If a layer has not changed, it is cached. By copying requirements.txt first and running pip install, that layer is cached. When you only change app code, Docker skips the slow pip install step.'},
    {'category':'docker','difficulty':'hard',
     'question':'What is the difference between ENTRYPOINT and CMD in a Dockerfile?',
     'options':['ENTRYPOINT is for Linux containers, CMD is for Windows containers','ENTRYPOINT sets the main process that cannot be overridden; CMD provides default arguments that can be overridden at runtime','They are interchangeable','ENTRYPOINT runs at build time, CMD runs at container start'],'answer_index':1,
     'explanation':'ENTRYPOINT defines the executable that always runs (e.g. python). CMD provides default arguments to ENTRYPOINT. You can override CMD at runtime with: docker run myimage --different-args. ENTRYPOINT is harder to override.'},
    {'category':'docker','difficulty':'easy',
     'question':'What does the -v flag do in "docker compose down -v"?',
     'options':['It shows verbose output','It also removes named volumes defined in the compose file','It validates the compose file','It forces removal of running containers'],'answer_index':1,
     'explanation':'docker compose down stops and removes containers. Adding -v also removes named volumes (e.g. database data). Use this for a clean start. Omit -v if you want to keep your data between restarts.'},

    # ── CI/CD ────────────────────────────────────
    {'category':'cicd','difficulty':'easy',
     'question':'What does CI/CD stand for?',
     'options':['Container Integration / Container Deployment','Continuous Integration / Continuous Deployment','Cloud Infrastructure / Cloud Deployment','Code Integration / Code Delivery'],'answer_index':1,
     'explanation':'CI (Continuous Integration) automates building and testing code on every push. CD (Continuous Deployment) automates deploying tested code to production. Together they eliminate manual deployment steps.'},
    {'category':'cicd','difficulty':'medium',
     'question':'What is OIDC authentication in the context of GitHub Actions and AWS?',
     'options':['A way to store AWS credentials in GitHub secrets','A protocol where GitHub proves its identity to AWS using short-lived tokens, eliminating the need to store permanent AWS credentials','An OAuth flow for GitHub users to log into AWS','A two-factor authentication method'],'answer_index':1,
     'explanation':'OIDC lets GitHub Actions assume an AWS IAM role using a cryptographically signed short-lived token. No permanent AWS credentials are stored in GitHub. This is the current industry standard for CI/CD AWS authentication.'},
    {'category':'cicd','difficulty':'medium',
     'question':'In a GitHub Actions workflow, what does "needs: build" do?',
     'options':['It installs build dependencies','It declares that the current job must wait for the build job to complete successfully before running','It imports artifacts from the build job','It specifies the build environment'],'answer_index':1,
     'explanation':'needs: [build] creates a dependency between jobs. The current job will only run if the specified jobs completed successfully. This lets you chain jobs: test → build → deploy.'},
    {'category':'cicd','difficulty':'hard',
     'question':'Why should Docker images be tagged with the git commit SHA in addition to "latest"?',
     'options':['The latest tag is not valid in ECR','The commit SHA tag gives you an immutable reference to the exact code version deployed, enabling precise rollbacks to any previous deployment','It reduces storage costs','It is required by Kubernetes'],'answer_index':1,
     'explanation':'latest is a mutable tag that always points to the newest image. The commit SHA (e.g. abc1234) is immutable — it always refers to that exact code. If a deployment causes issues, you can kubectl set image ... to any previous SHA for an instant rollback.'},
    {'category':'cicd','difficulty':'easy',
     'question':'What does "kubectl rollout status deployment/myapp" do?',
     'options':['Shows the rollout history','Blocks until the deployment finishes rolling out, returning success or failure','Pauses the rolling update','Shows the current replica count'],'answer_index':1,
     'explanation':'kubectl rollout status blocks the terminal (and CI/CD pipeline step) until the deployment completes. This is essential in CI/CD pipelines — without it, the pipeline would declare success before pods are actually ready.'},
]

def seed():
    # Skip if already seeded
    if User.query.filter_by(username='marcus_w').first():
        print('Seed data already exists — skipping')
        return

    # Create users and their scores
    for i, student in enumerate(DEMO_STUDENTS):
        user = User(username=student['username'], name=student['name'])
        db.session.add(user)
        db.session.flush()

        for cat, best in student['scores'].items():
            # Add 2-4 attempts per category spread over the last 3 weeks
            num_attempts = 3 + (i % 2)
            for j in range(num_attempts):
                score_pct = max(30, best - (20 - j * 7))
                correct = round(score_pct / 100 * 5)
                attempt = Attempt(
                    user_id=user.id, category=cat,
                    score=correct, total=5,
                    time_taken=60 + j * 15,
                    completed_at=datetime.now(timezone.utc) - timedelta(days=21 - j * 7)
                )
                db.session.add(attempt)

            cs = CategoryScore(user_id=user.id, category=cat,
                               best_score=best, attempts=num_attempts)
            db.session.add(cs)

    # Add all questions
    for q in QUESTIONS:
        question = Question(
            category=q['category'], difficulty=q['difficulty'],
            question=q['question'], options=json.dumps(q['options']),
            answer_index=q['answer_index'], explanation=q['explanation']
        )
        db.session.add(question)

    db.session.commit()
    print(f'Seeded {len(DEMO_STUDENTS)} students and {len(QUESTIONS)} questions')
