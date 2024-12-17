# Tensorflow image classification AWS MLOps project

This project is a simple example of how to deploy a pre-trained SageMaker JumpStart model using AWS CDK.

## Architecture

<img src="docs/architecture.svg" width="75%">

## Features

- CDK stack deployment
- SageMaker JumpStart model deployed with SageMaker endpoint
- Model versionning can be managed with SageMaker Model Registry
- Canary deployment can be managed with SageMaker endpoint configuration
- Lambda function to invoke the SageMaker endpoint
- API Gateway proxy to the Lambda function
- API Token for the API Gateway
- Custom domain for the API Gateway
- Horizontal scaling can be managed with the SageMaker endpoint configuration

## Prerequisites

- [AWS CLI](https://docs.aws.amazon.com/cli/latest/userguide/getting-started-install.html)
- Python 3.9
- Node.js
- [AWS CDK](https://docs.aws.amazon.com/cdk/v2/guide/getting_started.html)

Install the python dependencies:

```bash
pip install -r requirements.txt
```

Create a ACM certificate to be used with the custom domain:
- [Request a public certificate](https://eu-west-3.console.aws.amazon.com/acm/home?region=eu-west-3#/certificates/list)
- Choose your custom domain (e.g. `api.example.com` if you have a domain `example.com`).
- Validate the certificate with DNS validation from your domain provider with the CNAME name and value provided by ACM.
- Modify `stack/image_classification_demo_web_stack.py` file with the certificate ARN and the custom domain name.

## Deployment

Initialize the CDK project:

```bash
cdk bootstrap
```

Deploy the CDK stack:

```bash
cdk deploy --all
```

Point your custom domain to the API Gateway:
- Click on your custom domain and look for `API Gateway domain name` [link](https://eu-west-3.console.aws.amazon.com/apigateway/main/publish/domain-names?api=unselected&region=eu-west-3)
- update your DNS provider with your domain (e.g. `api.example.com`) and the `API Gateway domain name` as value

## Testing

Launch the test script:

```bash
cd tests
pytest
```

Or use locust to test the API Gateway, `tests/locust_stress.py`:
- Modify the x-api-key in the script with the API Gateway key
- Download the google.png image:

```bash
curl -o google.png https://www.google.com/images/branding/googlelogo/2x/googlelogo_color_272x92dp.png
```

```bash
locust -f locust_stress.py --host=https://api.example.com
```

Then open your browser at [http://localhost:8089](http://localhost:8089) and start the test.

## Cleanup

Delete the CDK stack:

```bash
cdk destroy --all
```

The destroy process might get stuck during the deletetion of the lambda function, if so, try deleting the associated security group manually.

Then:
- Delete the ACM certificate
- Delete the CDKToolkit stack from the [CloudFormation console](https://eu-west-3.console.aws.amazon.com/cloudformation)