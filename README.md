
## Secure Serverless Photo Upload & Viewer

A serverless web application built with AWS Lambda, API Gateway, S3, and DynamoDB that allows users to:
   
 - Upload multiple photos securely with a password.
- Store photos in an S3 bucket (with hashed password protection).
- Retrieve and view photos via a password-protected link.

This project is ideal for secure image sharing, personal galleries, or private photo vaults without needing a dedicated backend server.


## Features

- Password-protected photo uploads (PBKDF2-HMAC hashing).
- AWS S3 for secure image storage.
- AWS DynamoDB for metadata and password storage.
- Presigned URLs for secure temporary image access.
- Simple HTML/JS frontend for uploading & viewing photos.
- Fully serverless — scales automatically.

## Screenshots

![App Screenshot](assets/upload_form.png)
![App Screenshot](assets/photo_gallery.png)



## API Reference

#### Get all items

```http
  POST /
```

| Parameter | Type     | Description                |
| :-------- | :------- | :------------------------- |
| `password` | `string` | **Required**.Password for securing the upload |
| `photos` | `	string[]`| **Required**. Array of Base64-encoded images. |

#### Get item

```http
  GET /
```

| Parameter | Type     | Description                       |
| :-------- | :------- | :-------------------------------- |
| `id`      | `string` | **Required**. ID received from the upload API |
| `password`      | `string` | **Required**. Password used during upload |



## Appendix

- Passwords are never stored in plain text — they are salted & hashed using PBKDF2-HMAC.


## Acknowledgements
- AWS Documentation & Tutorials
 - [How to write a Good readme](https://bulldogjob.com/news/449-how-to-write-a-good-readme-for-your-github-project)


## Deployment

To deploy this project run

### Backend
- Create an S3 bucket (e.g., mybuckets654).
- Create a DynamoDB table (table006) with:
- Primary key: id (String)
- Deploy the Lambda function with the given Python code.
- Attach API Gateway (enable CORS) and deploy.
### Frontend
- Update the API_URL in index.html with your API Gateway endpoint.
- Host index.html on AWS Amplify, S3 static hosting, or any web server.




## License

[MIT](https://choosealicense.com/licenses/mit/)

