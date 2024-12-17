from aws_cdk import (
    Duration,
    Stack,
    aws_lambda as _lambda,
    aws_apigateway as apigw,
    aws_ec2 as ec2,
    aws_iam as iam,
    aws_ssm as ssm,
    aws_certificatemanager as acm,
)
from constructs import Construct


class ImageClassificationDemoWebStack(Stack):

    def __init__(self, scope: Construct, construct_id: str, vpc: ec2.IVpc, **kwargs) -> None:
        super().__init__(scope, construct_id, **kwargs)
        
        domain_name = 'api.your-domain.com'
        ssl_certificate_arn = 'arn:aws:acm:eu-west-3:69696969:certificate/ddwqdqwdwqdwqdwqdwq'
        api_stage_name = 'v1'
        
        certificate = acm.Certificate.from_certificate_arn(
            self,
            "certificate",
            certificate_arn=ssl_certificate_arn,
        )
        
        # --- IAM ----

        # Defines role for the AWS Lambda functions
        role = iam.Role(
            self,
            "ImageClassification-Lambda-Policy",
            assumed_by=iam.ServicePrincipal("lambda.amazonaws.com"),
        )
        role.add_managed_policy(
            iam.ManagedPolicy.from_aws_managed_policy_name("service-role/AWSLambdaBasicExecutionRole")
        )
        role.add_managed_policy(
            iam.ManagedPolicy.from_aws_managed_policy_name("service-role/AWSLambdaVPCAccessExecutionRole")
        )
        role.attach_inline_policy(
            iam.Policy(
                self,
                "sm-invoke-policy",
                statements=[
                    iam.PolicyStatement(
                        effect=iam.Effect.ALLOW,
                        actions=["sagemaker:InvokeEndpoint"],
                        resources=["*"],
                    )
                ],
            )
        )
        
        # --- Lambda Function ---

        # Defines an AWS Lambda function for Image Classification service
        lambda_img_classification = _lambda.Function(
            self,
            "lambda_image_classification",
            runtime=_lambda.Runtime.PYTHON_3_9,
            code=_lambda.Code.from_asset("code/lambda_image_classification"),
            handler="image_classification.lambda_handler",
            role=role,
            timeout=Duration.seconds(3),
            memory_size=128,
            vpc_subnets=ec2.SubnetSelection(subnet_type=ec2.SubnetType.PRIVATE_WITH_EGRESS),
            vpc=vpc,
        )
        
        # --- API Gateway ---

        # Defines an Amazon API Gateway endpoint for Image Classification service
        img_classification_apigw_endpoint = apigw.RestApi(
            self,
            "image_classification_apigw_endpoint",
            deploy_options={
                "stage_name": api_stage_name,
            },
        )
        
        classify_resource = img_classification_apigw_endpoint.root.add_resource("predict")
        classify_resource.add_method(
            "POST",
            apigw.LambdaIntegration(lambda_img_classification),
            api_key_required=True,
        )
        
        domain = apigw.DomainName(
            self,
            "api_domain_name",
            domain_name=domain_name,
            certificate=certificate,
        )
        domain.add_base_path_mapping(img_classification_apigw_endpoint, base_path=api_stage_name)
        
        # --- Usage Plan and API Key ---
        
        plan = apigw.UsagePlan(
            self,
            "image_classification_usage_plan",
            api_stages=[
                {
                    "api": img_classification_apigw_endpoint,
                    "stage": img_classification_apigw_endpoint.deployment_stage,
                }
            ],
            throttle={
                "rate_limit": 1, # requests per second
                "burst_limit": 2, # concurrent requests
            },
            quota= {
                "limit": 20,
                "period": apigw.Period.MONTH,
            }
        )
        
        key = apigw.ApiKey(
            self,
            "image_classification_api_key",
            api_key_name="test",
            enabled=True,
        )
        
        plan.add_api_key(key)

        ssm.StringParameter(
            self,
            "image_classification_api_endpoint",
            parameter_name="image_classification_api_endpoint",
            string_value=img_classification_apigw_endpoint.url,
        )
