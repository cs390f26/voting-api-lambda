## Overview

In this activity you will replace one of the mocks from the `voting-api-mock` version of the Voting App with a Lambda Function.


## Deploy the Voting App with API Gateway Mocks

The file `openapi.yaml` contains the same specification as the `voting-api-mock` implementaiton.  Deploy it as an API Gateway:

```bash
API_ID=$(aws apigateway import-rest-api \
  --region us-east-1 \
  --parameters endpointConfigurationTypes=REGIONAL \
  --body fileb://openapi.yaml \
  --query id --output text)

echo "$API_ID"
```

The following commands use the `$API_ID` variable created when the API Gateway was created.


## Deploy a stage

Deploy the API Gateway and verify that it works.

```bash
aws apigateway create-deployment \
  --region us-east-1 \
  --rest-api-id "$API_ID" \
  --stage-name prod
```


```bash
curl "https://$API_ID.execute-api.us-east-1.amazonaws.com/prod/polls/k7m2xq9p"
```

## Point the site at it

Download the `config.js` file from your bucket and replace the API ID in the URL.


```bash
aws s3 cp s3://BUCKET/config.js config.js
```

Replace `BUCKET` with that bucket name. Set this line. Use `https`, and do not add a trailing slash:

```javascript
const DEPLOY_URL = "https://API_ID.execute-api.us-east-1.amazonaws.com/prod";
```

Upload that file only:

```bash
aws s3 cp config.js s3://BUCKET/config.js
```

Open the bucket website endpoint and reload. The list shows the lunch poll and the library poll. Either row opens the lunch question. Create returns id `k7m2xq9p` and opens that poll. A vote succeeds, and the results stay at 43.


## Create the function

Use the AWS console in **US East (N. Virginia)**. The API you imported is in that Region. The function runs as `LabRole`, the role already in the lab account.

1. Open the Lambda console. Set the Region to **US East (N. Virginia)**.
2. Choose **Event functions**, then **Create Event Function**.
3. Choose **Author from scratch**.
4. For **Function name**, enter `voting-get-poll`.
5. For **Runtime**, choose **Python 3.12**.
6. Uner "Additional Settings," select "Custom execution role" and then select the `LabRole`.
7. Click **Create Event Function**.
8. Close the "Getting Started" dialog, if it opens.


## Add code to the function and deploy

The default code returns "Hello from Lambda!" and a status code of 200.  When you write code for a lambda method that will be the integration for an API Gateway HTTP endpoint, the following must be true:

* The code must be in a file named `lambda_function.py`.
* There must be a function named `lambda_handler` that takes two parameters, `event`, and `context`.
* The function must return a Python dictionary containing `statusCode` and `body`.

The code in `get_poll.py` satisfies these conditions.  In addition, notice that:

* The variable `HEADERS` (line 6) includes `"Access-Control-Allow-Origin": "*"`.  This is for cross-origin resource sharing (CORS).  The API Gateway is a different origin than the S3 bucket, and so this is required to tell the web browser to accept the content.  This header is included in the dictionary returned by the function (lines 45 and 46).
* The variable `POLLS` (line 11) is constant data.  In this example, the rest of the API endpoints are still mocks, so we have to return the same data as what they display to make the site act (somewhat) consistently.
* In the `handler` function we have `poll_id = event["pathParameters"]["pollId"]` (line 36).  The variable `event` will contain the data passed in by the API Gateway integration.  The API specification states that `pollId` will be a path parameter (e.g.`/poll/{pollId}`).
* The code `poll = POLLS.get(poll_id)` looks up the poll data from the `POLLS` variable, and if statement (lines 39 through 45) returns a 404 if the poll id isn't present.
* The code `return {"statusCode": 200, "headers": HEADERS, "body": json.dumps(poll)}` (line 46) returns a 200 status code with the data for the poll.


Add this code to the code for the function and then deploy the function:

1. Copy the code from `get_poll.py` and paste it into the editor window under the **Code** tab.
2. Click **Deploy**.


## Invoke the function

Call the function from the console before API Gateway is attached. The test event is the JSON API Gateway sends for this route. `pathParameters.pollId` is the id from the path.

Use this event for the library poll:



1. In the **Test** tab, under "Test event action," select "Create new event."
2. For **Event name**, enter `library`.
3. Replace the event JSON with the following:
  ```json
  {
    "pathParameters": {
      "pollId": "n4w8rt3c"
    }
  }
  ```
4. At the top of the dialog, Click **Save**.
5. Click on "Test" to invoke the lambda function. Open the Details of the "Executiong function: succeeded" and you will find:

```
{
  "statusCode": 200,
  "headers": {
    "Access-Control-Allow-Origin": "*",
    "Content-Type": "application/json"
  },
  "body": "{\"id\": \"n4w8rt3c\", \"question\": \"Should the library extend weekend hours?\", \"options\": [{\"number\": 1, \"text\": \"Yes\"}, {\"number\": 2, \"text\": \"No\"}], \"totalVotes\": 23}"
}
```


Create a second test event to test a bad `pollId`. 

named `missing`. Use the same JSON with `pollId` set to `nope`, save it, and run it. `statusCode` is 404, and the body says the poll was not found.

1. In the **Test** tab, under "Test event action," select "Create new event."
2. For **Event name**, enter `badId`.
3. Replace the event JSON with the following:
  ```json
  {
    "pathParameters": {
      "pollId": "badId"
    }
  }
  ```
4. At the top of the dialog, Click **Save**.
5. Click on "Test" to invoke the lambda function. Open the Details of the "Executiong function: succeeded" and you will find:

```
{
  "statusCode": 404,
  "headers": {
    "Access-Control-Allow-Origin": "*",
    "Content-Type": "application/json"
  },
  "body": "{\"error\": {\"code\": \"POLL_NOT_FOUND\", \"message\": \"Poll not found\"}}"
}
```


## Allow API Gateway to invoke the function

1. Choose the **Configuration** tab.
2. Choose **Permissions**.
3. In **Resource-based policy statements**, choose **Edit**.
4. Replace the policy document with:

```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Sid": "apigateway-get-poll",
      "Effect": "Allow",
      "Principal": {
        "Service": "apigateway.amazonaws.com"
      },
      "Action": "lambda:InvokeFunction",
      "Resource": "arn:aws:lambda:us-east-1:ACCOUNT_ID:function:voting-get-poll",
      "Condition": {
        "ArnLike": {
          "aws:SourceArn": "arn:aws:execute-api:us-east-1:ACCOUNT_ID:API_ID/*/GET/polls/*"
        }
      }
    }
  ]
}
```

  * Replace `ACCOUNT_ID` (in both `arns`) with your account ID (from the top-right menu of the console page)
  * Replace `API_ID` (in the second `arn`) with the API ID  (`echo $API_ID` in a terminal to get it)
5. Choose **Save**.


This allows this API to call the function on `GET /polls/{pollId}`.


## Attach the function to GET /polls/{pollId}

1. Open the API Gateway console.
2. Under **APIs**, choose the Poll API.
3. Choose **Resources**.
4. Choose the **GET** method on `/polls/{pollId}`.
5. Choose the **Integration request** tab, then choose **Edit**.
6. For **Integration type**, choose **Lambda function**.
7. Turn on **Lambda proxy integration**.
8. For **Lambda function**, choose `voting-get-poll`.
9. Choose **Save**.
10. If the console asks to give API Gateway permission to invoke the function, choose **OK**.


Lambda proxy integration passes the request to the function and returns the `statusCode`, headers, and body the function returns. API Gateway invokes the function with POST. The browser still calls this route with GET.

The site still shows the lunch question for every id. The `prod` stage is still the previous deployment.


## Deploy the stage again

1. Choose **Deploy API**.
2. For **Stage**, choose `prod`.
3. Choose **Deploy**.


The invoke URL does not change. `config.js` stays as it is.


## Check the poll route 

Use these URLs or use the one displayed on the API Gateway site.

```bash
curl "https://$API_ID.execute-api.us-east-1.amazonaws.com/prod/polls/k7m2xq9p"
curl "https://$API_ID.execute-api.us-east-1.amazonaws.com/prod/polls/n4w8rt3c"
curl "https://$API_ID.execute-api.us-east-1.amazonaws.com/prod/polls/nope"
```

The lunch id returns the lunch question. The library id returns the weekend-hours question, with choices Yes and No. `nope` returns HTTP 404 and `Poll not found`. The list is still the two fixed polls.

Reload the bucket website. The list is unchanged. The library row opens the library question. The lunch row opens the lunch question. Create still returns id `k7m2xq9p`. A vote still succeeds, and the results stay at 43. Opening `vote.html?id=nope` shows `Poll not found`.



## Delete the API and the function

1. In the Lambda console, open **Event functions**.
2. Select `voting-get-poll`.
3. Choose **Actions**, then **Delete**.
4. Type `confirm`, and choose **Delete**.
5. In the API Gateway console, open the list of APIs.
6. Select the API whose id you printed.
7. Choose **Delete**, and confirm.

